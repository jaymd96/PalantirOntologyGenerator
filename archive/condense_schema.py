#!/usr/bin/env python3
"""
Condensed Schema Generator with Contextual Analysis

Analyzes JSON to find patterns using contextual path analysis and generates
condensed Python type definitions with proper optional field detection.

Features:
- Path-aware type grouping
- Configurable merge thresholds
- Optional field detection based on presence statistics
- Bottom-up type resolution
- Outputs Python TypedDict or Pydantic models
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple, Optional
from collections import defaultdict, Counter
import hashlib


class TypeOccurrence:
    """Represents a single occurrence of a type at a specific path"""

    def __init__(self, path: str, fields: Dict[str, str], depth: int, parent_path: str = None):
        self.path = path
        self.fields = fields  # {field_name: type_signature}
        self.depth = depth
        self.parent_path = parent_path


class TypePattern:
    """Represents a merged type pattern with optional field tracking"""

    def __init__(self, pattern_id: str):
        self.pattern_id = pattern_id
        self.occurrences: List[TypeOccurrence] = []
        self.all_fields: Set[str] = set()  # Union of all fields seen
        self.field_counts: Counter = Counter()  # How many times each field appears
        self.field_types: Dict[str, Set[str]] = defaultdict(set)  # Track type variations
        self.generated_name: Optional[str] = None

    def add_occurrence(self, occurrence: TypeOccurrence):
        """Add an occurrence and update statistics"""
        self.occurrences.append(occurrence)
        for field_name, field_type in occurrence.fields.items():
            self.all_fields.add(field_name)
            self.field_counts[field_name] += 1
            self.field_types[field_name].add(field_type)

    def get_required_fields(self, threshold: float = 0.8) -> Set[str]:
        """Get fields that appear in threshold% or more of occurrences"""
        min_count = len(self.occurrences) * threshold
        return {field for field, count in self.field_counts.items() if count >= min_count}

    def get_optional_fields(self, threshold: float = 0.8) -> Set[str]:
        """Get fields that appear in less than threshold% of occurrences"""
        return self.all_fields - self.get_required_fields(threshold)

    def get_field_presence_ratio(self, field: str) -> float:
        """Get the ratio of occurrences where this field appears"""
        if not self.occurrences:
            return 0.0
        return self.field_counts[field] / len(self.occurrences)


class SchemaCondenser:
    """Analyzes JSON and condenses to minimal type definitions"""

    def __init__(self, merge_threshold: float = 0.7, optional_threshold: float = 0.8,
                 same_path_only: bool = False):
        self.merge_threshold = merge_threshold
        self.optional_threshold = optional_threshold
        self.same_path_only = same_path_only

        # Track all type occurrences by path
        self.occurrences_by_path: Dict[str, List[TypeOccurrence]] = defaultdict(list)

        # Final merged patterns
        self.patterns: Dict[str, TypePattern] = {}

        # Type naming
        self.type_counter: Counter = Counter()

    def get_simple_type(self, value: Any) -> str:
        """Get simplified type string"""
        if value is None:
            return 'null'
        elif isinstance(value, bool):
            return 'bool'
        elif isinstance(value, int):
            return 'int'
        elif isinstance(value, float):
            return 'float'
        elif isinstance(value, str):
            return 'str'
        elif isinstance(value, list):
            return 'list'
        elif isinstance(value, dict):
            return 'dict'
        else:
            return 'Any'

    def normalize_path(self, path: str) -> str:
        """Normalize array paths to canonical form"""
        # Convert root.items[0].field -> root.items[*].field
        import re
        return re.sub(r'\[\d+\]', '[*]', path)

    def get_parent_path(self, path: str) -> Optional[str]:
        """Extract parent path"""
        parts = path.rsplit('.', 1)
        if len(parts) > 1:
            return parts[0]
        # Handle array index paths
        parts = path.rsplit('[', 1)
        if len(parts) > 1:
            return parts[0]
        return None

    def extract_structure(self, path: str, value: Any, depth: int = 0, parent_path: str = None):
        """Recursively extract type structures with path context"""

        if isinstance(value, dict):
            # Build field signature for this object
            fields = {}
            for key, nested_value in value.items():
                nested_path = f"{path}.{key}"
                simple_type = self.get_simple_type(nested_value)

                if simple_type == 'dict':
                    # Recursively process nested object
                    self.extract_structure(nested_path, nested_value, depth + 1, path)
                    # Reference the nested type
                    fields[key] = f'<object>'
                elif simple_type == 'list' and len(nested_value) > 0:
                    # Process array items
                    for i, item in enumerate(nested_value[:10]):  # Sample first 10
                        item_path = f"{nested_path}[{i}]"
                        self.extract_structure(item_path, item, depth + 1, nested_path)
                    # Determine array item type
                    first_item_type = self.get_simple_type(nested_value[0])
                    if first_item_type == 'dict':
                        fields[key] = f'List[<object>]'
                    else:
                        fields[key] = f'List[{first_item_type}]'
                else:
                    fields[key] = simple_type

            # Store this occurrence
            normalized_path = self.normalize_path(path)
            occurrence = TypeOccurrence(normalized_path, fields, depth, parent_path)
            self.occurrences_by_path[normalized_path].append(occurrence)

    def calculate_field_overlap(self, fields1: Dict[str, str], fields2: Dict[str, str]) -> float:
        """Calculate field overlap ratio (Jaccard similarity)"""
        keys1 = set(fields1.keys())
        keys2 = set(fields2.keys())

        if not keys1 and not keys2:
            return 1.0
        if not keys1 or not keys2:
            return 0.0

        intersection = len(keys1 & keys2)
        union = len(keys1 | keys2)

        return intersection / union if union > 0 else 0.0

    def merge_occurrences(self):
        """Merge type occurrences into patterns using bottom-up approach"""

        # Sort paths by depth (deepest first for bottom-up)
        sorted_paths = sorted(
            self.occurrences_by_path.keys(),
            key=lambda p: p.count('.') + p.count('['),
            reverse=True
        )

        for path in sorted_paths:
            occurrences = self.occurrences_by_path[path]

            if self.same_path_only:
                # Each path gets its own pattern
                pattern_id = path
                if pattern_id not in self.patterns:
                    self.patterns[pattern_id] = TypePattern(pattern_id)

                for occ in occurrences:
                    self.patterns[pattern_id].add_occurrence(occ)
            else:
                # Group by field similarity
                # Try to merge with existing patterns
                merged = False

                for occ in occurrences:
                    best_match = None
                    best_score = 0.0

                    # Try to find existing pattern to merge with
                    for pattern_id, pattern in self.patterns.items():
                        if not pattern.occurrences:
                            continue

                        # Calculate average field overlap with this pattern
                        overlaps = [
                            self.calculate_field_overlap(occ.fields, existing.fields)
                            for existing in pattern.occurrences
                        ]
                        avg_overlap = sum(overlaps) / len(overlaps)

                        if avg_overlap >= self.merge_threshold and avg_overlap > best_score:
                            best_score = avg_overlap
                            best_match = pattern_id

                    if best_match:
                        # Merge with existing pattern
                        self.patterns[best_match].add_occurrence(occ)
                    else:
                        # Create new pattern
                        pattern_id = f"pattern_{len(self.patterns)}"
                        self.patterns[pattern_id] = TypePattern(pattern_id)
                        self.patterns[pattern_id].add_occurrence(occ)

    def generate_type_names(self):
        """Generate meaningful names for patterns"""

        # Filter out patterns with no fields
        valid_patterns = [p for p in self.patterns.values() if p.all_fields]

        # Sort by usage count
        valid_patterns.sort(key=lambda p: len(p.occurrences), reverse=True)

        for pattern in valid_patterns:
            # Extract common path components
            path_parts = []
            for occ in pattern.occurrences:
                parts = occ.path.replace('root.', '').replace('[*]', '').split('.')
                parts = [p for p in parts if p and not p.isdigit()]
                if parts:
                    path_parts.append(parts[-1])  # Use last component

            if path_parts:
                # Use most common last component
                most_common = Counter(path_parts).most_common(1)[0][0]
                base_name = self._to_pascal_case(most_common)
            else:
                base_name = 'Type'

            # Ensure uniqueness
            self.type_counter[base_name] += 1
            if self.type_counter[base_name] > 1:
                pattern.generated_name = f"{base_name}{self.type_counter[base_name]}"
            else:
                pattern.generated_name = base_name

    def _to_pascal_case(self, s: str) -> str:
        """Convert to PascalCase"""
        if '_' in s:
            return ''.join(word.capitalize() for word in s.split('_'))
        return s[0].upper() + s[1:] if s else 'Type'

    def export_to_json(self) -> Dict:
        """Export patterns to JSON format for optimizer"""
        patterns_data = []

        for pattern_id, pattern in self.patterns.items():
            if not pattern.generated_name:
                continue

            patterns_data.append({
                'pattern_id': pattern_id,
                'generated_name': pattern.generated_name,
                'occurrences_count': len(pattern.occurrences),
                'all_fields': list(pattern.all_fields),
                'field_counts': dict(pattern.field_counts),
                'field_types': {k: list(v) for k, v in pattern.field_types.items()}
            })

        total_occurrences = sum(len(occs) for occs in self.occurrences_by_path.values())

        return {
            'patterns': patterns_data,
            'pattern_count': len(patterns_data),
            'total_occurrences': total_occurrences,
            'unique_paths': len(self.occurrences_by_path),
            'merge_threshold': self.merge_threshold,
            'optional_threshold': self.optional_threshold
        }

    def generate_python_typed_dict(self, root_name: str = "Root") -> str:
        """Generate Python TypedDict definitions"""

        output = []
        output.append("# Auto-generated TypedDict definitions")
        output.append("from typing import TypedDict, List, Optional, Union, Any\n")

        # Sort patterns by name
        patterns_sorted = sorted(
            [p for p in self.patterns.values() if p.generated_name],
            key=lambda p: p.generated_name
        )

        for pattern in patterns_sorted:
            output.append(f"class {pattern.generated_name}(TypedDict, total=False):")

            required = pattern.get_required_fields(self.optional_threshold)
            optional = pattern.get_optional_fields(self.optional_threshold)

            if not pattern.all_fields:
                output.append("    pass")
            else:
                # Required fields first
                for field in sorted(required):
                    types = pattern.field_types[field]
                    type_str = self._resolve_python_type(field, types, pattern)
                    output.append(f"    {field}: {type_str}  # Required ({pattern.get_field_presence_ratio(field):.0%})")

                # Optional fields
                for field in sorted(optional):
                    types = pattern.field_types[field]
                    type_str = self._resolve_python_type(field, types, pattern)
                    output.append(f"    {field}: Optional[{type_str}]  # Optional ({pattern.get_field_presence_ratio(field):.0%})")

            output.append("")

        # Add statistics
        output.append("\n# Pattern Statistics:")
        output.append(f"# Total patterns: {len(patterns_sorted)}")
        output.append(f"# Merge threshold: {self.merge_threshold}")
        output.append(f"# Optional threshold: {self.optional_threshold}")

        for pattern in sorted(patterns_sorted, key=lambda p: len(p.occurrences), reverse=True)[:10]:
            output.append(f"# - {pattern.generated_name}: {len(pattern.occurrences)} occurrences, {len(pattern.all_fields)} fields")

        return "\n".join(output)

    def _resolve_python_type(self, field: str, types: Set[str], pattern: TypePattern) -> str:
        """Resolve the Python type for a field"""

        if len(types) == 1:
            type_str = list(types)[0]
        else:
            # Multiple types seen - use Union
            type_str = f"Union[{', '.join(sorted(types))}]"

        # Handle special cases
        if type_str == '<object>':
            return 'dict'  # Or try to resolve to actual type name
        elif type_str.startswith('List[<object>]'):
            return 'List[dict]'

        return type_str

    def print_summary(self):
        """Print condensation summary"""

        print("\n" + "="*80)
        print("SCHEMA CONDENSATION SUMMARY")
        print("="*80 + "\n")

        print(f"Merge threshold: {self.merge_threshold} (field overlap)")
        print(f"Optional threshold: {self.optional_threshold} (presence ratio)")
        print(f"Same path only: {self.same_path_only}")
        print()

        total_occurrences = sum(len(occs) for occs in self.occurrences_by_path.values())
        print(f"Total object occurrences analyzed: {total_occurrences}")
        print(f"Unique paths found: {len(self.occurrences_by_path)}")
        print(f"Condensed to patterns: {len(self.patterns)}")

        if self.patterns:
            reduction = (1 - len(self.patterns) / total_occurrences) * 100
            print(f"Reduction: {reduction:.1f}%")

        print("\nTop patterns by usage:")
        print("-" * 80)

        patterns_sorted = sorted(
            [p for p in self.patterns.values() if p.generated_name],
            key=lambda p: len(p.occurrences),
            reverse=True
        )[:15]

        for pattern in patterns_sorted:
            required = len(pattern.get_required_fields(self.optional_threshold))
            optional = len(pattern.get_optional_fields(self.optional_threshold))
            print(f"\n  {pattern.generated_name}")
            print(f"    Occurrences: {len(pattern.occurrences)}")
            print(f"    Fields: {len(pattern.all_fields)} ({required} required, {optional} optional)")

            # Show sample paths
            sample_paths = list(set(occ.path for occ in pattern.occurrences[:3]))
            if sample_paths:
                print(f"    Sample paths: {', '.join(sample_paths[:2])}")

        print("\n" + "="*80 + "\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: python condense_schema.py <json_file> [options]")
        print("\nOptions:")
        print("  --output <file>         Write output to file")
        print("  --format <type>         Output format: python (default) or json")
        print("  --name <name>           Root type name (default: Root)")
        print("  --merge-threshold <n>   Field overlap to merge types (0.0-1.0, default: 0.7)")
        print("  --optional-threshold <n> Presence ratio for required fields (0.0-1.0, default: 0.8)")
        print("  --same-path-only        Only merge objects at identical paths (strictest)")
        print("  --quiet                 Suppress summary output (for use in optimizer)")
        print("\nExamples:")
        print("  python condense_schema.py data.json")
        print("  python condense_schema.py data.json --merge-threshold 0.8 --optional-threshold 0.9")
        print("  python condense_schema.py data.json --same-path-only --output types.py")
        print("  python condense_schema.py data.json --format json --output result.json")
        sys.exit(1)

    # Parse arguments
    json_file = sys.argv[1]
    output_file = None
    output_format = 'python'
    root_name = 'Root'
    merge_threshold = 0.7
    optional_threshold = 0.8
    same_path_only = False
    quiet = False

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--output' and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--format' and i + 1 < len(sys.argv):
            output_format = sys.argv[i + 1].lower()
            i += 2
        elif sys.argv[i] == '--name' and i + 1 < len(sys.argv):
            root_name = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--merge-threshold' and i + 1 < len(sys.argv):
            merge_threshold = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--optional-threshold' and i + 1 < len(sys.argv):
            optional_threshold = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--same-path-only':
            same_path_only = True
            i += 1
        elif sys.argv[i] == '--quiet':
            quiet = True
            i += 1
        else:
            i += 1

    # Load JSON
    path = Path(json_file)
    if not path.exists():
        print(f"Error: File not found: {json_file}")
        sys.exit(1)

    if not quiet:
        print(f"Analyzing: {json_file}\n")

    try:
        with open(path, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON - {e}")
        sys.exit(1)

    # Analyze
    condenser = SchemaCondenser(
        merge_threshold=merge_threshold,
        optional_threshold=optional_threshold,
        same_path_only=same_path_only
    )

    # Extract structures
    if isinstance(data, list):
        for i, item in enumerate(data):
            condenser.extract_structure(f"root[{i}]", item)
    else:
        condenser.extract_structure("root", data)

    # Merge and name
    condenser.merge_occurrences()
    condenser.generate_type_names()

    # Print summary (unless quiet mode)
    if not quiet:
        condenser.print_summary()

    # Generate output
    if output_format == 'json':
        result = json.dumps(condenser.export_to_json(), indent=2)
    else:
        result = condenser.generate_python_typed_dict(root_name)

    # Output
    if output_file:
        with open(output_file, 'w') as f:
            f.write(result)
        if not quiet:
            print(f"\n✓ Output written to: {output_file}\n")
    else:
        if output_format == 'json':
            print(result)
        else:
            if not quiet:
                print("\n" + "="*80)
                print("GENERATED PYTHON TYPES")
                print("="*80 + "\n")
            print(result)
            if not quiet:
                print()


if __name__ == '__main__':
    main()
