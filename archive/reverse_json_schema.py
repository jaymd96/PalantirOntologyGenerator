#!/usr/bin/env python3
"""
JSON Schema Reverse Engineer

Analyzes one or more JSON files to infer their schema structure.
Useful for understanding undocumented APIs and data formats.

Features:
- Type detection (string, number, boolean, null, array, object)
- Nested object and array handling
- Pattern detection for strings (dates, emails, URLs, UUIDs, etc.)
- Statistical analysis when multiple samples provided
- Optional/required field detection
- Value range detection for numbers
- Enum detection for low-cardinality fields
"""

import json
import sys
import re
from pathlib import Path
from typing import Any, Dict, List, Set, Union
from collections import defaultdict, Counter
from datetime import datetime


class SchemaInferrer:
    """Infers JSON schema from one or more JSON documents"""

    def __init__(self):
        self.field_stats = defaultdict(lambda: {
            'types': Counter(),
            'null_count': 0,
            'total_count': 0,
            'values': [],
            'nested_schema': None
        })

        # Regex patterns for common string formats
        self.patterns = {
            'uuid': re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.I),
            'iso_datetime': re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}'),
            'date': re.compile(r'^\d{4}-\d{2}-\d{2}$'),
            'email': re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'),
            'url': re.compile(r'^https?://'),
            'vin': re.compile(r'^[A-HJ-NPR-Z0-9]{17}$'),
            'phone': re.compile(r'^[\d\s\-\(\)\+]{10,}$'),
            'postcode_uk': re.compile(r'^[A-Z]{1,2}\d{1,2}[A-Z]?\s?\d[A-Z]{2}$', re.I),
            'currency': re.compile(r'^\$?\d+\.?\d{0,2}$'),
        }

    def detect_string_pattern(self, value: str) -> str:
        """Detect if a string matches common patterns"""
        for pattern_name, regex in self.patterns.items():
            if regex.match(value):
                return pattern_name
        return 'string'

    def get_type_info(self, value: Any) -> Dict[str, Any]:
        """Get detailed type information for a value"""
        if value is None:
            return {'type': 'null'}

        elif isinstance(value, bool):
            return {'type': 'boolean'}

        elif isinstance(value, int):
            return {'type': 'integer', 'value': value}

        elif isinstance(value, float):
            return {'type': 'number', 'value': value}

        elif isinstance(value, str):
            pattern = self.detect_string_pattern(value)
            return {
                'type': 'string',
                'pattern': pattern,
                'length': len(value),
                'value': value
            }

        elif isinstance(value, list):
            return {'type': 'array', 'length': len(value)}

        elif isinstance(value, dict):
            return {'type': 'object', 'keys': len(value)}

        else:
            return {'type': 'unknown'}

    def analyze_value(self, path: str, value: Any):
        """Analyze a single value and update statistics"""
        stats = self.field_stats[path]
        stats['total_count'] += 1

        type_info = self.get_type_info(value)
        base_type = type_info['type']

        if base_type == 'null':
            stats['null_count'] += 1
            stats['types']['null'] += 1
            return

        # Track type frequency
        if base_type == 'string' and type_info.get('pattern') != 'string':
            stats['types'][type_info['pattern']] += 1
        else:
            stats['types'][base_type] += 1

        # Store sample values (limit to 100 unique values)
        if len(stats['values']) < 100:
            if base_type in ('string', 'integer', 'number', 'boolean'):
                val = type_info.get('value', value)
                if val not in stats['values']:
                    stats['values'].append(val)

        # Recursively analyze nested structures
        if base_type == 'object':
            for key, nested_value in value.items():
                nested_path = f"{path}.{key}"
                self.analyze_value(nested_path, nested_value)

        elif base_type == 'array':
            if len(value) > 0:
                # Analyze array items
                for i, item in enumerate(value[:10]):  # Sample first 10 items
                    item_path = f"{path}[*]"
                    self.analyze_value(item_path, item)

    def analyze_json(self, data: Union[Dict, List], root_name: str = "root"):
        """Analyze a JSON document"""
        if isinstance(data, dict):
            self.analyze_value(root_name, data)
        elif isinstance(data, list):
            # If root is an array, analyze each item
            for item in data:
                self.analyze_value(root_name, item)
        else:
            self.analyze_value(root_name, data)

    def generate_schema(self, min_confidence: float = 0.8) -> Dict[str, Any]:
        """
        Generate a schema from analyzed data

        Args:
            min_confidence: Minimum ratio for a field to be considered required (0.0-1.0)
        """
        schema = {}

        for path, stats in sorted(self.field_stats.items()):
            # Determine primary type(s)
            total_non_null = stats['total_count'] - stats['null_count']

            if total_non_null == 0:
                primary_type = 'null'
            else:
                # Get most common type
                type_counts = [(t, c) for t, c in stats['types'].items() if t != 'null']
                type_counts.sort(key=lambda x: x[1], reverse=True)
                primary_type = type_counts[0][0] if type_counts else 'null'

            # Calculate if field is required
            presence_ratio = stats['total_count'] / max(stats['total_count'], 1)
            null_ratio = stats['null_count'] / stats['total_count'] if stats['total_count'] > 0 else 0
            is_required = presence_ratio >= min_confidence and null_ratio < (1 - min_confidence)

            # Build field schema
            field_schema = {
                'type': primary_type,
                'required': is_required,
                'nullable': null_ratio > 0,
                'observed_count': stats['total_count'],
                'null_count': stats['null_count'],
            }

            # Add type distribution if multiple types seen
            if len(stats['types']) > 1:
                field_schema['type_distribution'] = dict(stats['types'])

            # Add value information
            if stats['values']:
                unique_count = len(stats['values'])

                # If low cardinality, might be an enum
                if unique_count <= 10 and stats['total_count'] >= 3:
                    field_schema['possible_enum'] = True
                    field_schema['enum_values'] = sorted(stats['values'])

                # Add range for numbers
                if primary_type in ('integer', 'number'):
                    numeric_values = [v for v in stats['values'] if isinstance(v, (int, float))]
                    if numeric_values:
                        field_schema['min'] = min(numeric_values)
                        field_schema['max'] = max(numeric_values)
                        field_schema['sample_values'] = numeric_values[:5]

                # Add length info for strings
                elif primary_type == 'string' or primary_type in self.patterns.keys():
                    field_schema['sample_values'] = stats['values'][:5]

            schema[path] = field_schema

        return schema

    def print_schema_tree(self, schema: Dict[str, Any]):
        """Print schema in a tree-like format"""
        print("\n" + "="*80)
        print("INFERRED JSON SCHEMA")
        print("="*80 + "\n")

        current_depth = []

        for path, field_info in sorted(schema.items()):
            parts = path.replace('[*]', '[]').split('.')

            # Calculate indentation
            depth = len(parts) - 1
            field_name = parts[-1]

            # Print field
            indent = "  " * depth
            required_marker = "* " if field_info['required'] else "  "
            nullable_marker = "?" if field_info['nullable'] else ""
            type_str = field_info['type']

            print(f"{indent}{required_marker}{field_name}{nullable_marker}: {type_str}")

            # Print additional info
            if field_info.get('possible_enum'):
                enum_str = ", ".join(str(v) for v in field_info['enum_values'])
                print(f"{indent}    └─ enum: [{enum_str}]")

            elif 'min' in field_info and 'max' in field_info:
                print(f"{indent}    └─ range: {field_info['min']} to {field_info['max']}")

            elif field_info.get('sample_values'):
                samples = ", ".join(str(v)[:30] for v in field_info['sample_values'][:3])
                print(f"{indent}    └─ samples: {samples}")

            if field_info.get('type_distribution') and len(field_info['type_distribution']) > 1:
                dist_str = ", ".join(f"{t}({c})" for t, c in field_info['type_distribution'].items())
                print(f"{indent}    └─ types: {dist_str}")

        print("\n" + "="*80)
        print("LEGEND:")
        print("  * = Required field (present in >80% of samples)")
        print("  ? = Nullable field (null values observed)")
        print("="*80 + "\n")

    def export_json_schema(self, schema: Dict[str, Any], output_path: str):
        """Export as JSON Schema draft-07 format"""
        # This is a simplified conversion - real JSON Schema is more complex
        json_schema = {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {},
            "required": []
        }

        # Build nested structure
        root_fields = {}
        for path, field_info in schema.items():
            parts = path.split('.')
            if len(parts) == 2 and parts[0] == 'root':
                field_name = parts[1].replace('[*]', '')

                prop_schema = {"type": field_info['type']}

                if field_info.get('possible_enum'):
                    prop_schema['enum'] = field_info['enum_values']

                if 'min' in field_info:
                    prop_schema['minimum'] = field_info['min']
                if 'max' in field_info:
                    prop_schema['maximum'] = field_info['max']

                if field_info['nullable']:
                    prop_schema['type'] = [field_info['type'], 'null']

                json_schema['properties'][field_name] = prop_schema

                if field_info['required']:
                    json_schema['required'].append(field_name)

        with open(output_path, 'w') as f:
            json.dump(json_schema, f, indent=2)

        print(f"JSON Schema exported to: {output_path}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python reverse_json_schema.py <json_file1> [json_file2] ...")
        print("\nAnalyzes JSON files to reverse-engineer their schema")
        print("\nOptions:")
        print("  --output <file>    Export JSON Schema to file")
        print("  --confidence <n>   Confidence threshold for required fields (0.0-1.0, default: 0.8)")
        print("\nExample:")
        print("  python reverse_json_schema.py sample1.json sample2.json --output schema.json")
        sys.exit(1)

    # Parse arguments
    json_files = []
    output_file = None
    confidence = 0.8

    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--output' and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        elif arg == '--confidence' and i + 1 < len(sys.argv):
            confidence = float(sys.argv[i + 1])
            i += 2
        elif not arg.startswith('--'):
            json_files.append(arg)
            i += 1
        else:
            i += 1

    if not json_files:
        print("Error: No JSON files specified")
        sys.exit(1)

    # Analyze files
    inferrer = SchemaInferrer()

    print(f"\nAnalyzing {len(json_files)} JSON file(s)...\n")

    for json_file in json_files:
        path = Path(json_file)
        if not path.exists():
            print(f"Warning: File not found: {json_file}")
            continue

        print(f"  Reading: {json_file}")

        try:
            with open(path, 'r') as f:
                data = json.load(f)

            inferrer.analyze_json(data)
            print(f"    ✓ Analyzed successfully")

        except json.JSONDecodeError as e:
            print(f"    ✗ JSON parse error: {e}")
        except Exception as e:
            print(f"    ✗ Error: {e}")

    # Generate schema
    schema = inferrer.generate_schema(min_confidence=confidence)

    # Print results
    inferrer.print_schema_tree(schema)

    # Export if requested
    if output_file:
        inferrer.export_json_schema(schema, output_file)

    # Summary statistics
    print("\nSUMMARY:")
    print(f"  Total fields discovered: {len(schema)}")
    required_count = sum(1 for f in schema.values() if f['required'])
    print(f"  Required fields: {required_count}")
    nullable_count = sum(1 for f in schema.values() if f['nullable'])
    print(f"  Nullable fields: {nullable_count}")
    enum_count = sum(1 for f in schema.values() if f.get('possible_enum'))
    print(f"  Possible enums: {enum_count}")
    print()


if __name__ == '__main__':
    main()
