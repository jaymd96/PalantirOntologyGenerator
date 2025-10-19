#!/usr/bin/env python3
"""
Foundry Dataset Discovery CLI

Discovers Foundry datasets, analyzes schemas, infers foreign keys, and generates/updates ontologies.
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
import configparser

# Import our analyzer
from foreign_key_analyzer import (
    ForeignKeyAnalyzer, Dataset, Column, InferredRelationship, ConfidenceLevel
)

# Import ontology tools
from ontology_editor import OntologyEditor
from ontology_generator import OntologyBuilder
from transaction_manager import TransactionManager


# Type mapping from Foundry to Palantir base types
FOUNDRY_TO_PALANTIR_TYPE_MAP = {
    # String types
    "STRING": "STRING",
    "TEXT": "STRING",
    "VARCHAR": "STRING",

    # Numeric types
    "INTEGER": "INTEGER",
    "INT": "INTEGER",
    "BIGINT": "LONG",
    "LONG": "LONG",
    "DOUBLE": "DOUBLE",
    "FLOAT": "FLOAT",
    "DECIMAL": "DOUBLE",
    "NUMERIC": "DOUBLE",

    # Boolean
    "BOOLEAN": "BOOLEAN",
    "BOOL": "BOOLEAN",

    # Date/Time
    "DATE": "DATE",
    "TIMESTAMP": "TIMESTAMP",
    "DATETIME": "TIMESTAMP",

    # Geospatial
    "GEOPOINT": "GEOPOINT",
    "GEOGRAPHY": "GEOSHAPE",

    # Arrays
    "ARRAY": "ARRAY",
}


class FoundryConfig:
    """Manages Foundry authentication configuration"""

    CONFIG_FILE = Path.home() / ".foundry_config"

    @classmethod
    def save_config(cls, hostname: str, token: str):
        """Save Foundry configuration"""
        config = configparser.ConfigParser()
        config['foundry'] = {
            'hostname': hostname,
            'token': token
        }
        with open(cls.CONFIG_FILE, 'w') as f:
            config.write(f)
        os.chmod(cls.CONFIG_FILE, 0o600)  # Secure permissions

    @classmethod
    def load_config(cls) -> Optional[Dict[str, str]]:
        """Load Foundry configuration"""
        if not cls.CONFIG_FILE.exists():
            return None

        config = configparser.ConfigParser()
        config.read(cls.CONFIG_FILE)

        if 'foundry' not in config:
            return None

        return {
            'hostname': config['foundry'].get('hostname'),
            'token': config['foundry'].get('token')
        }


class FoundryClient:
    """Wrapper for Foundry SDK operations"""

    def __init__(self, hostname: str, token: str):
        self.hostname = hostname
        self.token = token
        self._client = None

    def _get_client(self):
        """Lazy-load Foundry client"""
        if self._client is None:
            try:
                from foundry import FoundryClient as FC
                from foundry.v1 import FoundryClient as FCv1

                # Try both client versions
                try:
                    self._client = FCv1(
                        auth_token=self.token,
                        hostname=self.hostname
                    )
                except:
                    self._client = FC(
                        auth_token=self.token,
                        hostname=self.hostname
                    )
            except ImportError:
                print_error("Foundry SDK not installed. Install with: pip install foundry-platform-sdk")
                sys.exit(1)

        return self._client

    def list_datasets_in_folder(self, folder_rid: str) -> List[Dict[str, Any]]:
        """List all datasets in a folder"""
        client = self._get_client()
        datasets = []

        try:
            # Get folder contents
            response = client.ontology.list_folder_children(folder_rid)

            for item in response:
                if item.get('type') == 'dataset':
                    dataset_info = {
                        'rid': item.get('rid'),
                        'path': item.get('path'),
                        'name': self._extract_name_from_path(item.get('path', ''))
                    }
                    datasets.append(dataset_info)

        except Exception as e:
            print_error(f"Failed to list datasets: {e}")

        return datasets

    def get_dataset_schema(self, dataset_rid: str) -> Optional[Dict[str, Any]]:
        """Get schema for a dataset"""
        client = self._get_client()

        try:
            # Get dataset metadata
            dataset = client.datasets.get(dataset_rid)

            # Get schema
            schema = client.datasets.get_schema(dataset_rid)

            return {
                'rid': dataset_rid,
                'name': dataset.get('name', ''),
                'path': dataset.get('path', ''),
                'schema': schema
            }

        except Exception as e:
            print_error(f"Failed to get schema for {dataset_rid}: {e}")
            return None

    def _extract_name_from_path(self, path: str) -> str:
        """Extract dataset name from path"""
        if not path:
            return "Unknown"
        return path.split('/')[-1]


# Output formatting
def print_header(text: str):
    """Print section header"""
    print(f"\n{'=' * 80}")
    print(f"  {text}")
    print(f"{'=' * 80}\n")


def print_info(text: str):
    """Print info message"""
    print(f"ℹ {text}")


def print_success(text: str):
    """Print success message"""
    print(f"✓ {text}")


def print_error(text: str):
    """Print error message"""
    print(f"✗ {text}", file=sys.stderr)


def print_warning(text: str):
    """Print warning message"""
    print(f"⚠ {text}")


# Commands

def cmd_configure(args):
    """Configure Foundry authentication"""
    print_header("Configure Foundry Authentication")

    # Get credentials
    hostname = args.hostname
    token = args.token

    if not hostname:
        hostname = input("Foundry hostname (e.g., mycompany.palantirfoundry.com): ").strip()

    if not token:
        token = input("Auth token: ").strip()

    if not hostname or not token:
        print_error("Hostname and token are required")
        sys.exit(1)

    # Save config
    FoundryConfig.save_config(hostname, token)
    print_success(f"Configuration saved to {FoundryConfig.CONFIG_FILE}")
    print_info("Credentials are stored securely with 600 permissions")


def cmd_discover(args):
    """Discover datasets in a folder"""
    print_header(f"Discovering Datasets in Folder")

    # Load config
    config = FoundryConfig.load_config()
    if not config:
        print_error("Not configured. Run: foundry-cli configure")
        sys.exit(1)

    # Create client
    client = FoundryClient(config['hostname'], config['token'])

    print_info(f"Folder RID: {args.folder_rid}")
    print_info("Fetching datasets...\n")

    # List datasets
    datasets = client.list_datasets_in_folder(args.folder_rid)

    if not datasets:
        print_warning("No datasets found in folder")
        return

    print_success(f"Found {len(datasets)} dataset(s):\n")

    for ds in datasets:
        print(f"  • {ds['name']}")
        print(f"    RID: {ds['rid']}")
        print(f"    Path: {ds['path']}")
        print()

    # Save to JSON if requested
    if args.output:
        output_path = Path(args.output)
        with open(output_path, 'w') as f:
            json.dump(datasets, f, indent=2)
        print_success(f"Saved to {output_path}")


def cmd_analyze(args):
    """Analyze a single dataset schema"""
    print_header(f"Analyzing Dataset Schema")

    # Load config
    config = FoundryConfig.load_config()
    if not config:
        print_error("Not configured. Run: foundry-cli configure")
        sys.exit(1)

    # Create client
    client = FoundryClient(config['hostname'], config['token'])

    print_info(f"Dataset RID: {args.dataset_rid}")
    print_info("Fetching schema...\n")

    # Get schema
    dataset_info = client.get_dataset_schema(args.dataset_rid)

    if not dataset_info:
        print_error("Failed to retrieve schema")
        sys.exit(1)

    print_success(f"Dataset: {dataset_info['name']}")
    print_info(f"Path: {dataset_info['path']}")

    # Display schema
    schema = dataset_info.get('schema', {})
    fields = schema.get('fields', []) if isinstance(schema, dict) else schema

    print(f"\nColumns ({len(fields)}):")
    print("-" * 80)

    for field in fields:
        field_name = field.get('name', 'unknown')
        field_type = field.get('type', 'unknown')
        nullable = field.get('nullable', True)

        # Map to Palantir type
        palantir_type = FOUNDRY_TO_PALANTIR_TYPE_MAP.get(field_type.upper(), 'STRING')

        nullable_str = "nullable" if nullable else "required"
        print(f"  {field_name:30s} {field_type:15s} → {palantir_type:15s} ({nullable_str})")

    # Save to JSON if requested
    if args.output:
        output_path = Path(args.output)
        with open(output_path, 'w') as f:
            json.dump(dataset_info, f, indent=2)
        print(f"\n")
        print_success(f"Saved to {output_path}")


def cmd_infer_relationships(args):
    """Infer foreign key relationships between datasets"""
    print_header("Inferring Foreign Key Relationships")

    # Load config
    config = FoundryConfig.load_config()
    if not config:
        print_error("Not configured. Run: foundry-cli configure")
        sys.exit(1)

    # Create client
    client = FoundryClient(config['hostname'], config['token'])

    print_info(f"Folder RID: {args.folder_rid}")
    print_info("Step 1: Discovering datasets...\n")

    # List datasets
    dataset_infos = client.list_datasets_in_folder(args.folder_rid)

    if not dataset_infos:
        print_warning("No datasets found")
        return

    print_success(f"Found {len(dataset_infos)} datasets")

    print_info("Step 2: Fetching schemas...\n")

    # Fetch schemas
    datasets = []
    for ds_info in dataset_infos:
        schema_info = client.get_dataset_schema(ds_info['rid'])
        if schema_info:
            # Convert to analyzer format
            columns = []
            schema = schema_info.get('schema', {})
            fields = schema.get('fields', []) if isinstance(schema, dict) else schema

            for field in fields:
                col = Column(
                    name=field.get('name', ''),
                    type=field.get('type', 'STRING'),
                    nullable=field.get('nullable', True)
                )
                columns.append(col)

            dataset = Dataset(
                name=schema_info['name'],
                rid=schema_info['rid'],
                columns=columns,
                path=schema_info.get('path')
            )
            datasets.append(dataset)

    print_success(f"Loaded {len(datasets)} schemas")

    print_info("Step 3: Analyzing relationships...\n")

    # Analyze relationships
    analyzer = ForeignKeyAnalyzer()
    relationships = analyzer.analyze_folder(datasets)

    # Generate report
    report = analyzer.generate_relationship_report(relationships)
    print(report)

    # Save to JSON if requested
    if args.output:
        output_path = Path(args.output)

        # Convert to JSON-serializable format
        relationships_json = []
        for rel in relationships:
            relationships_json.append({
                'source_dataset': rel.source_dataset,
                'source_dataset_rid': rel.source_dataset_rid,
                'source_column': rel.source_column,
                'target_dataset': rel.target_dataset,
                'target_dataset_rid': rel.target_dataset_rid,
                'relationship_type': rel.relationship_type,
                'confidence': rel.confidence.value,
                'inference_strategy': rel.inference_strategy,
                'notes': rel.notes
            })

        with open(output_path, 'w') as f:
            json.dump(relationships_json, f, indent=2)

        print_success(f"\nSaved relationships to {output_path}")


def cmd_generate_ontology(args):
    """Generate new ontology from Foundry datasets"""
    print_header("Generating Ontology from Foundry Datasets")

    # Load config
    config = FoundryConfig.load_config()
    if not config:
        print_error("Not configured. Run: foundry-cli configure")
        sys.exit(1)

    # Create client
    client = FoundryClient(config['hostname'], config['token'])

    print_info(f"Folder RID: {args.folder_rid}")
    print_info(f"Ontology name: {args.ontology_name}")
    print_info(f"Output file: {args.output}")
    print()

    # Discover datasets
    print_info("Step 1: Discovering datasets...")
    dataset_infos = client.list_datasets_in_folder(args.folder_rid)

    if not dataset_infos:
        print_error("No datasets found")
        sys.exit(1)

    print_success(f"Found {len(dataset_infos)} datasets")

    # Fetch schemas
    print_info("Step 2: Fetching schemas...")
    datasets = []

    for ds_info in dataset_infos:
        schema_info = client.get_dataset_schema(ds_info['rid'])
        if schema_info:
            columns = []
            schema = schema_info.get('schema', {})
            fields = schema.get('fields', []) if isinstance(schema, dict) else schema

            for field in fields:
                col = Column(
                    name=field.get('name', ''),
                    type=field.get('type', 'STRING'),
                    nullable=field.get('nullable', True)
                )
                columns.append(col)

            dataset = Dataset(
                name=schema_info['name'],
                rid=schema_info['rid'],
                columns=columns,
                path=schema_info.get('path')
            )
            datasets.append(dataset)

    print_success(f"Loaded {len(datasets)} schemas")

    # Infer relationships
    print_info("Step 3: Inferring relationships...")
    analyzer = ForeignKeyAnalyzer()
    relationships = analyzer.analyze_folder(datasets)
    print_success(f"Inferred {len(relationships)} relationships")

    # Generate ontology
    print_info("Step 4: Building ontology...")

    builder = OntologyBuilder(args.ontology_name)

    # Add object types for each dataset
    object_types = {}

    for dataset in datasets:
        # Create object type
        # Use first column as primary key (or look for ID-like column)
        primary_key = None
        for col in dataset.columns:
            col_lower = col.name.lower()
            if 'id' in col_lower or 'key' in col_lower or 'rid' in col_lower:
                primary_key = col.name
                break

        if not primary_key and dataset.columns:
            primary_key = dataset.columns[0].name

        # Normalize name for API name
        api_name = dataset.name.replace(' ', '_').replace('-', '_')

        obj_type = builder.add_object_type(
            api_name=api_name,
            object_id=f"foundry.{api_name.lower()}",
            primary_key=primary_key
        )

        object_types[dataset.name] = obj_type

        # Add properties
        for col in dataset.columns:
            # Map Foundry type to Palantir type
            palantir_type = FOUNDRY_TO_PALANTIR_TYPE_MAP.get(col.type.upper(), 'STRING')

            # Determine if searchable/sortable
            searchable = palantir_type == 'STRING'
            sortable = palantir_type in ['INTEGER', 'LONG', 'DOUBLE', 'FLOAT', 'DATE', 'TIMESTAMP']

            # Add property
            if palantir_type == 'STRING':
                obj_type.add_string_property(col.name, col.name, searchable=searchable)
            elif palantir_type == 'INTEGER':
                obj_type.add_integer_property(col.name, col.name, sortable=sortable)
            elif palantir_type == 'LONG':
                obj_type.add_long_property(col.name, col.name, sortable=sortable)
            elif palantir_type == 'DOUBLE':
                obj_type.add_double_property(col.name, col.name, sortable=sortable)
            elif palantir_type == 'FLOAT':
                obj_type.add_float_property(col.name, col.name, sortable=sortable)
            elif palantir_type == 'BOOLEAN':
                obj_type.add_boolean_property(col.name, col.name)
            elif palantir_type == 'DATE':
                obj_type.add_date_property(col.name, col.name, sortable=sortable)
            elif palantir_type == 'TIMESTAMP':
                obj_type.add_timestamp_property(col.name, col.name, sortable=sortable)
            elif palantir_type == 'GEOPOINT':
                obj_type.add_geopoint_property(col.name, col.name)
            else:
                # Default to string
                obj_type.add_string_property(col.name, col.name, searchable=True)

    print_success(f"Created {len(object_types)} object types")

    # Add relationships (only HIGH and VERY_HIGH confidence)
    print_info("Step 5: Adding relationships...")

    added_relationships = 0
    for rel in relationships:
        if rel.confidence in [ConfidenceLevel.HIGH, ConfidenceLevel.VERY_HIGH]:
            try:
                # Normalize names
                source_name = rel.source_dataset.replace(' ', '_').replace('-', '_')
                target_name = rel.target_dataset.replace(' ', '_').replace('-', '_')

                # Create relationship ID from column name
                rel_id = f"{source_name.lower()}_{rel.source_column.lower()}"

                builder.add_relationship(
                    relationship_id=rel_id,
                    one_type=target_name,
                    many_type=source_name
                )
                added_relationships += 1
            except Exception as e:
                print_warning(f"Failed to add relationship {rel.source_column}: {e}")

    print_success(f"Added {added_relationships} relationships")

    # Export
    print_info("Step 6: Exporting ontology...")
    output_path = Path(args.output)
    builder.export(str(output_path))

    print_success(f"Ontology saved to {output_path}")

    # Print summary
    print_header("Summary")
    print(f"  Object Types: {len(object_types)}")
    print(f"  Relationships: {added_relationships}")
    print(f"  Confidence: Only HIGH and VERY_HIGH relationships included")


def cmd_update_ontology(args):
    """Update existing ontology with datasets from Foundry"""
    print_header("Updating Existing Ontology")

    # Load config
    config = FoundryConfig.load_config()
    if not config:
        print_error("Not configured. Run: foundry-cli configure")
        sys.exit(1)

    ontology_path = Path(args.ontology_file)
    if not ontology_path.exists():
        print_error(f"Ontology file not found: {ontology_path}")
        sys.exit(1)

    print_info(f"Folder RID: {args.folder_rid}")
    print_info(f"Ontology file: {ontology_path}")
    print()

    # Start transaction
    print_info("Starting transaction...")
    TransactionManager.begin(ontology_path)

    try:
        # Create client
        client = FoundryClient(config['hostname'], config['token'])

        # Discover datasets
        print_info("Step 1: Discovering datasets...")
        dataset_infos = client.list_datasets_in_folder(args.folder_rid)

        if not dataset_infos:
            print_error("No datasets found")
            TransactionManager.rollback()
            sys.exit(1)

        print_success(f"Found {len(dataset_infos)} datasets")

        # Fetch schemas
        print_info("Step 2: Fetching schemas...")
        datasets = []

        for ds_info in dataset_infos:
            schema_info = client.get_dataset_schema(ds_info['rid'])
            if schema_info:
                columns = []
                schema = schema_info.get('schema', {})
                fields = schema.get('fields', []) if isinstance(schema, dict) else schema

                for field in fields:
                    col = Column(
                        name=field.get('name', ''),
                        type=field.get('type', 'STRING'),
                        nullable=field.get('nullable', True)
                    )
                    columns.append(col)

                dataset = Dataset(
                    name=schema_info['name'],
                    rid=schema_info['rid'],
                    columns=columns,
                    path=schema_info.get('path')
                )
                datasets.append(dataset)

        print_success(f"Loaded {len(datasets)} schemas")

        # Infer relationships
        print_info("Step 3: Inferring relationships...")
        analyzer = ForeignKeyAnalyzer()
        relationships = analyzer.analyze_folder(datasets)
        print_success(f"Inferred {len(relationships)} relationships")

        # Load ontology editor
        print_info("Step 4: Updating ontology...")

        working_file = TransactionManager.get_working_file()
        with open(working_file, 'r') as f:
            data = json.load(f)

        editor = OntologyEditor(data)

        # Add object types
        added_objects = 0
        for dataset in datasets:
            # Find primary key
            primary_key = None
            for col in dataset.columns:
                col_lower = col.name.lower()
                if 'id' in col_lower or 'key' in col_lower or 'rid' in col_lower:
                    primary_key = col.name
                    break

            if not primary_key and dataset.columns:
                primary_key = dataset.columns[0].name

            # Add object type with backing dataset
            api_name = dataset.name.replace(' ', '_').replace('-', '_')

            try:
                editor.add_object_type(
                    api_name=api_name,
                    primary_key=primary_key,
                    backing_dataset_rid=dataset.rid,
                    use_shortcode=True
                )

                # Add properties with column mapping
                for col in dataset.columns:
                    palantir_type = FOUNDRY_TO_PALANTIR_TYPE_MAP.get(col.type.upper(), 'STRING')

                    editor.add_property(
                        object_type_api_name=api_name,
                        prop_id=col.name,
                        base_type=palantir_type,
                        column_name=col.name
                    )

                added_objects += 1
                print_success(f"Added object type: {api_name}")

            except ValueError as e:
                print_warning(f"Skipped {api_name}: {e}")

        print_success(f"Added {added_objects} object types")

        # Add relationships (only HIGH and VERY_HIGH confidence)
        print_info("Step 5: Adding relationships...")

        added_relationships = 0
        for rel in relationships:
            if rel.confidence in [ConfidenceLevel.HIGH, ConfidenceLevel.VERY_HIGH]:
                try:
                    source_name = rel.source_dataset.replace(' ', '_').replace('-', '_')
                    target_name = rel.target_dataset.replace(' ', '_').replace('-', '_')

                    rel_id = f"{source_name.lower()}_{rel.source_column.lower()}"

                    editor.add_relationship(
                        one_type=target_name,
                        many_type=source_name,
                        relationship_id=rel_id
                    )
                    added_relationships += 1
                    print_success(f"Added relationship: {rel_id}")

                except ValueError as e:
                    print_warning(f"Skipped relationship {rel.source_column}: {e}")

        print_success(f"Added {added_relationships} relationships")

        # Save changes
        print_info("Step 6: Saving changes...")
        with open(working_file, 'w') as f:
            json.dump(editor.data, f, indent=2)

        # Commit transaction
        print_info("Committing transaction...")
        result_path = TransactionManager.commit()

        print_success(f"Ontology updated: {result_path}")

        # Print summary
        print_header("Summary")
        print(f"  Object Types Added: {added_objects}")
        print(f"  Relationships Added: {added_relationships}")
        print(f"  Confidence: Only HIGH and VERY_HIGH relationships included")

    except Exception as e:
        print_error(f"Update failed: {e}")
        print_info("Rolling back transaction...")
        TransactionManager.rollback()
        raise


def cmd_llm_guide(args):
    """Print LLM usage guide"""
    guide_path = Path(__file__).parent / "foundry_llms.txt"

    if guide_path.exists():
        with open(guide_path, 'r') as f:
            print(f.read())
    else:
        print_error(f"Guide not found: {guide_path}")
        print_info("Generate the guide with: foundry-cli --create-guide")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Foundry Dataset Discovery and Ontology Generation Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Configure authentication
  foundry-cli configure --hostname mycompany.palantirfoundry.com --token <token>

  # Discover datasets
  foundry-cli discover ri.foundry.main.folder.abc123...

  # Analyze single dataset
  foundry-cli analyze ri.foundry.main.dataset.xyz789...

  # Infer relationships
  foundry-cli infer-relationships ri.foundry.main.folder.abc123...

  # Generate new ontology
  foundry-cli generate-ontology ri.foundry.main.folder.abc123... "Supply Chain" -o ontology.json

  # Update existing ontology
  foundry-cli update-ontology ri.foundry.main.folder.abc123... my_ontology.json

  # Print LLM guide
  foundry-cli --llm-txt-guide
        """
    )

    parser.add_argument('--llm-txt-guide', action='store_true',
                        help='Print LLM usage guide')

    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Configure
    p_config = subparsers.add_parser('configure', help='Configure Foundry authentication')
    p_config.add_argument('--hostname', help='Foundry hostname')
    p_config.add_argument('--token', help='Auth token')

    # Discover
    p_discover = subparsers.add_parser('discover', help='Discover datasets in folder')
    p_discover.add_argument('folder_rid', help='Folder RID')
    p_discover.add_argument('-o', '--output', help='Output JSON file')

    # Analyze
    p_analyze = subparsers.add_parser('analyze', help='Analyze dataset schema')
    p_analyze.add_argument('dataset_rid', help='Dataset RID')
    p_analyze.add_argument('-o', '--output', help='Output JSON file')

    # Infer relationships
    p_infer = subparsers.add_parser('infer-relationships', help='Infer foreign keys')
    p_infer.add_argument('folder_rid', help='Folder RID')
    p_infer.add_argument('-o', '--output', help='Output JSON file')

    # Generate ontology
    p_generate = subparsers.add_parser('generate-ontology', help='Generate new ontology')
    p_generate.add_argument('folder_rid', help='Folder RID')
    p_generate.add_argument('ontology_name', help='Ontology display name')
    p_generate.add_argument('-o', '--output', required=True, help='Output ontology JSON file')

    # Update ontology
    p_update = subparsers.add_parser('update-ontology', help='Update existing ontology')
    p_update.add_argument('folder_rid', help='Folder RID')
    p_update.add_argument('ontology_file', help='Existing ontology JSON file')

    args = parser.parse_args()

    # Handle --llm-txt-guide flag
    if args.llm_txt_guide:
        cmd_llm_guide(args)
        sys.exit(0)

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Dispatch commands
    commands = {
        'configure': cmd_configure,
        'discover': cmd_discover,
        'analyze': cmd_analyze,
        'infer-relationships': cmd_infer_relationships,
        'generate-ontology': cmd_generate_ontology,
        'update-ontology': cmd_update_ontology,
    }

    handler = commands.get(args.command)
    if handler:
        handler(args)
    else:
        print_error(f"Unknown command: {args.command}")
        sys.exit(1)


if __name__ == '__main__':
    main()
