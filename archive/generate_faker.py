#!/usr/bin/env python3
"""
Pydantic + Faker Generator

Converts TypedDict schema definitions to Pydantic models with Faker factory methods.
Generates realistic fake data that matches the JSON structure.

Usage:
    python generate_faker.py schema_types.py --output faker_models.py
"""

import sys
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional


class FakerGenerator:
    """Generates Pydantic models with Faker factories from TypedDict definitions"""

    def __init__(self):
        self.classes: Dict[str, Dict] = {}  # class_name -> {fields: [...], imports: [...]}
        self.type_mapping = {
            'str': 'fake.pystr()',
            'int': 'fake.pyint()',
            'float': 'fake.pyfloat()',
            'bool': 'fake.pybool()',
            'dict': 'fake.pydict()',
            'Any': 'fake.pystr()',  # Default to string for Any
        }

    def parse_typeddict_file(self, file_path: str):
        """Parse a TypedDict file and extract class definitions"""

        with open(file_path, 'r') as f:
            content = f.read()

        # Extract class definitions
        class_pattern = r'class\s+(\w+)\(TypedDict.*?\):\s*(.*?)(?=\n\nclass|\n\n#|\Z)'
        matches = re.findall(class_pattern, content, re.DOTALL)

        for class_name, body in matches:
            fields = self._parse_class_body(body)
            if fields:  # Only store non-empty classes
                self.classes[class_name] = {'fields': fields}

    def _parse_class_body(self, body: str) -> List[Dict]:
        """Parse the body of a class to extract fields"""

        fields = []

        # Match field definitions like: field_name: Type  # Comment
        field_pattern = r'(\w+):\s*([^#\n]+?)(?:\s*#\s*(.*?))?$'

        for line in body.split('\n'):
            line = line.strip()
            if not line or line == 'pass':
                continue

            match = re.match(field_pattern, line)
            if match:
                field_name, field_type, comment = match.groups()
                field_type = field_type.strip()

                # Determine if optional
                is_optional = 'Optional' in field_type or (comment and 'Optional' in comment)
                is_required = comment and 'Required' in comment

                # Extract percentage if available
                presence_pct = 100
                if comment:
                    pct_match = re.search(r'\((\d+)%\)', comment)
                    if pct_match:
                        presence_pct = int(pct_match.group(1))

                fields.append({
                    'name': field_name,
                    'type': field_type,
                    'optional': is_optional or (not is_required and presence_pct < 100),
                    'presence': presence_pct
                })

        return fields

    def generate_pydantic_models(self) -> str:
        """Generate Pydantic models with Faker methods"""

        output = []

        # Header
        output.append("# Auto-generated Pydantic models with Faker factories")
        output.append("from pydantic import BaseModel, Field")
        output.append("from typing import Optional, List, Union, Any, Dict")
        output.append("from faker import Faker")
        output.append("")
        output.append("fake = Faker()")
        output.append("")

        # Generate classes
        for class_name, class_info in sorted(self.classes.items()):
            output.extend(self._generate_class(class_name, class_info))
            output.append("")

        return "\n".join(output)

    def _generate_class(self, class_name: str, class_info: Dict) -> List[str]:
        """Generate a single Pydantic class with Faker factory"""

        lines = []
        fields = class_info['fields']

        # Class definition
        lines.append(f"class {class_name}(BaseModel):")

        if not fields:
            lines.append("    pass")
            return lines

        # Field definitions
        for field in fields:
            field_name = field['name']
            field_type = self._convert_type_to_pydantic(field['type'])
            is_optional = field['optional']

            if is_optional:
                # Make field optional with None default
                if 'Optional' not in field_type:
                    field_type = f"Optional[{field_type}]"
                lines.append(f"    {field_name}: {field_type} = None")
            else:
                lines.append(f"    {field_name}: {field_type}")

        lines.append("")

        # Faker factory method
        lines.append("    @classmethod")
        lines.append(f"    def generate_fake(cls, **overrides) -> '{class_name}':")
        lines.append("        \"\"\"Generate a fake instance with optional field overrides\"\"\"")
        lines.append("        data = {")

        for field in fields:
            faker_call = self._get_faker_call(field)
            lines.append(f"            '{field['name']}': {faker_call},")

        lines.append("        }")
        lines.append("        data.update(overrides)")
        lines.append("        return cls(**data)")

        return lines

    def _convert_type_to_pydantic(self, type_str: str) -> str:
        """Convert TypedDict type annotations to Pydantic-compatible types"""

        # Handle Union types
        type_str = type_str.replace('Union[', 'Union[').strip()

        # Replace 'dict' with 'Dict[str, Any]'
        if type_str == 'dict':
            return 'Dict[str, Any]'

        # Handle List[dict]
        if 'List[dict]' in type_str:
            type_str = type_str.replace('List[dict]', 'List[Dict[str, Any]]')

        # Handle <object> placeholders
        type_str = type_str.replace('<object>', 'Dict[str, Any]')

        # Handle null -> None
        type_str = type_str.replace('null', 'None')

        return type_str

    def _get_faker_call(self, field: Dict) -> str:
        """Get appropriate Faker method call for a field"""

        field_type = field['type']
        field_name = field['name'].lower()
        is_optional = field['optional']

        # If optional and low presence, randomly return None
        if is_optional and field['presence'] < 80:
            faker_expr = self._get_faker_for_type(field_type, field_name)
            return f"{faker_expr} if fake.pybool() else None"
        else:
            return self._get_faker_for_type(field_type, field_name)

    def _get_faker_for_type(self, field_type: str, field_name: str = '') -> str:
        """Get Faker expression for a given type"""

        # Handle Optional types
        if field_type.startswith('Optional['):
            inner_type = field_type[9:-1]  # Extract inner type
            return self._get_faker_for_type(inner_type, field_name)

        # Handle List types
        if field_type.startswith('List['):
            inner_type = field_type[5:-1]
            inner_faker = self._get_faker_for_type(inner_type, field_name)
            return f"[{inner_faker} for _ in range(fake.pyint(min_value=1, max_value=5))]"

        # Handle Union types - use first type
        if field_type.startswith('Union['):
            types = field_type[6:-1].split(',')
            first_type = types[0].strip()
            return self._get_faker_for_type(first_type, field_name)

        # Direct type mapping
        for base_type, faker_call in self.type_mapping.items():
            if field_type == base_type:
                return faker_call

        # Handle dict/Dict
        if 'dict' in field_type.lower():
            return 'fake.pydict()'

        # Default fallback
        return 'fake.pystr()'

    def print_summary(self):
        """Print generation summary"""

        print("\n" + "="*80)
        print("FAKER GENERATION SUMMARY")
        print("="*80 + "\n")

        print(f"Total classes generated: {len(self.classes)}")

        # Count optional vs required fields
        total_fields = 0
        optional_fields = 0

        for class_info in self.classes.values():
            for field in class_info['fields']:
                total_fields += 1
                if field['optional']:
                    optional_fields += 1

        print(f"Total fields: {total_fields}")
        print(f"Optional fields: {optional_fields} ({optional_fields/total_fields*100:.1f}%)")
        print(f"Required fields: {total_fields - optional_fields}")

        print("\nTop 10 classes by field count:")
        print("-" * 80)

        classes_by_size = sorted(
            [(name, len(info['fields'])) for name, info in self.classes.items()],
            key=lambda x: x[1],
            reverse=True
        )[:10]

        for class_name, field_count in classes_by_size:
            print(f"  {class_name}: {field_count} fields")

        print("\n" + "="*80 + "\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_faker.py <typeddict_file.py> [options]")
        print("\nOptions:")
        print("  --output <file>     Write output to file (default: print to stdout)")
        print("\nExample:")
        print("  python generate_faker.py schema_types.py --output faker_models.py")
        print("")
        print("Then use the generated models:")
        print("  from faker_models import Vehicle")
        print("  fake_vehicle = Vehicle.generate_fake()")
        print("  print(fake_vehicle.model_dump_json(indent=2))")
        sys.exit(1)

    # Parse arguments
    input_file = sys.argv[1]
    output_file = None

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--output' and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # Validate input file
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"Error: File not found: {input_file}")
        sys.exit(1)

    print(f"Analyzing: {input_file}\n")

    # Generate
    generator = FakerGenerator()
    generator.parse_typeddict_file(input_file)
    generator.print_summary()

    # Generate Pydantic models
    result = generator.generate_pydantic_models()

    # Output
    if output_file:
        with open(output_file, 'w') as f:
            f.write(result)
        print(f"\n✓ Pydantic models written to: {output_file}\n")
        print("Usage example:")
        print(f"  from {Path(output_file).stem} import YourClassName")
        print("  instance = YourClassName.generate_fake()")
        print("  print(instance.model_dump_json(indent=2))")
    else:
        print("\n" + "="*80)
        print("GENERATED PYDANTIC MODELS")
        print("="*80 + "\n")
        print(result)
        print()


if __name__ == '__main__':
    main()
