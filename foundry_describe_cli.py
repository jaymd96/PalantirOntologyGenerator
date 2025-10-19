#!/usr/bin/env python3
"""
Foundry Dataset Description Generator (LLM-Powered)

Uses an LLM (Claude) to automatically generate meaningful descriptions for
Foundry datasets and their columns by analyzing schema and sample data.
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import List, Dict, Optional, Any
import anthropic
from dataclasses import dataclass

# Import Foundry tools
from foundry_dataset_cli import FoundryClient, FoundryConfig, print_header, print_info, print_success, print_error, print_warning
from foundry_schema_updater import DatasetSchemaUpdater


@dataclass
class DatasetDescription:
    """Holds generated descriptions for a dataset"""
    dataset_rid: str
    dataset_name: str
    dataset_description: str
    column_descriptions: Dict[str, str]  # column_name -> description
    custom_metadata: Dict[str, Dict[str, str]]  # column_name -> {key: value}


class LLMDescriptionGenerator:
    """Generates descriptions using Claude API"""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize with Claude API key"""
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("Claude API key required. Set ANTHROPIC_API_KEY environment variable or pass api_key parameter.")

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = "claude-3-5-sonnet-20241022"

    def generate_dataset_descriptions(
        self,
        dataset_name: str,
        dataset_path: str,
        columns: List[Dict[str, Any]],
        sample_data: Optional[List[Dict[str, Any]]] = None,
        context: Optional[str] = None
    ) -> DatasetDescription:
        """
        Generate descriptions for a dataset and all its columns.

        Args:
            dataset_name: Name of the dataset
            dataset_path: Foundry path of the dataset
            columns: List of column metadata (name, type, nullable)
            sample_data: Optional sample rows for better context
            context: Optional additional context about the data domain

        Returns:
            DatasetDescription object with generated descriptions
        """
        print_info(f"Generating descriptions for: {dataset_name}")

        # Build prompt
        prompt = self._build_description_prompt(
            dataset_name, dataset_path, columns, sample_data, context
        )

        # Call Claude
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.3,  # Lower temperature for more consistent output
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            # Parse response
            response_text = response.content[0].text

            # Extract JSON from response
            descriptions = self._parse_description_response(response_text)

            return DatasetDescription(
                dataset_rid="",  # Will be filled in by caller
                dataset_name=dataset_name,
                dataset_description=descriptions.get('dataset_description', ''),
                column_descriptions=descriptions.get('column_descriptions', {}),
                custom_metadata=descriptions.get('custom_metadata', {})
            )

        except Exception as e:
            print_error(f"Failed to generate descriptions: {e}")
            raise

    def _build_description_prompt(
        self,
        dataset_name: str,
        dataset_path: str,
        columns: List[Dict[str, Any]],
        sample_data: Optional[List[Dict[str, Any]]],
        context: Optional[str]
    ) -> str:
        """Build the prompt for Claude"""

        # Format columns
        columns_text = "\n".join([
            f"  - {col['name']} ({col['type']}, {'nullable' if col.get('nullable', True) else 'required'})"
            for col in columns
        ])

        # Format sample data if available
        sample_text = ""
        if sample_data:
            sample_text = "\n\nSample Data (first 5 rows):\n"
            sample_text += json.dumps(sample_data[:5], indent=2)

        # Add context if provided
        context_text = ""
        if context:
            context_text = f"\n\nAdditional Context:\n{context}"

        prompt = f"""You are analyzing a Palantir Foundry dataset to generate meaningful descriptions.

Dataset Information:
- Name: {dataset_name}
- Path: {dataset_path}

Schema:
{columns_text}{sample_text}{context_text}

Please generate:
1. A concise description of the dataset (1-2 sentences explaining what this dataset contains and its purpose)
2. A description for each column (1 sentence explaining what the column represents)
3. Custom metadata tags for columns where appropriate (e.g., pii=true, data_category=identifier/contact_info/financial/temporal/measurement)

Respond in the following JSON format:
{{
  "dataset_description": "Description of the entire dataset",
  "column_descriptions": {{
    "column_name": "Description of this column",
    ...
  }},
  "custom_metadata": {{
    "column_name": {{
      "pii": "true|false",
      "data_category": "identifier|contact_info|financial|temporal|measurement|categorical|other"
    }},
    ...
  }}
}}

Guidelines:
- Be concise and technical
- Focus on WHAT the data represents, not HOW it's used
- For ID columns: Specify if it's a unique identifier, foreign key, or reference
- For date/time columns: Specify what event the timestamp represents
- For numeric columns: Include units if obvious from context (e.g., "in USD", "in days")
- Mark columns with PII (personally identifiable information) appropriately
- Use data_category to classify the type of information

Respond with ONLY the JSON, no additional text."""

        return prompt

    def _parse_description_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Claude's JSON response"""
        try:
            # Try to extract JSON from response
            # Handle cases where Claude adds markdown formatting
            response_text = response_text.strip()

            # Remove markdown code blocks if present
            if response_text.startswith('```'):
                lines = response_text.split('\n')
                # Remove first line (```json or ```)
                lines = lines[1:]
                # Remove last line (```)
                if lines[-1].strip() == '```':
                    lines = lines[:-1]
                response_text = '\n'.join(lines)

            # Parse JSON
            descriptions = json.loads(response_text)

            return descriptions

        except json.JSONDecodeError as e:
            print_error(f"Failed to parse LLM response as JSON: {e}")
            print_error(f"Response: {response_text}")
            raise


class FoundryDescriptionUpdater:
    """Updates Foundry dataset descriptions"""

    def __init__(self, foundry_sdk_client=None):
        """
        Initialize with optional Foundry SDK client.

        Args:
            foundry_sdk_client: Optional FoundryClient from foundry_sdk library.
                               If None, will attempt to create one from config.
        """
        self.foundry_sdk_client = foundry_sdk_client

    def apply_descriptions(
        self,
        dataset_rid: str,
        descriptions: DatasetDescription,
        branch_name: str = "master",
        dry_run: bool = False
    ):
        """
        Apply generated descriptions to Foundry dataset.

        Args:
            dataset_rid: Dataset RID
            descriptions: Generated descriptions
            branch_name: Branch to update
            dry_run: If True, only print what would be done
        """
        print_info(f"Applying descriptions to dataset: {descriptions.dataset_name}")

        # Build column updates in format expected by DatasetSchemaUpdater
        column_updates = {}

        for column_name, description in descriptions.column_descriptions.items():
            update = {'description': description}

            # Add custom metadata if available
            if column_name in descriptions.custom_metadata:
                update['custom_metadata'] = descriptions.custom_metadata[column_name]

            column_updates[column_name] = update

        if dry_run:
            print_warning("DRY RUN - No changes will be made\n")
            print(f"Dataset: {descriptions.dataset_name}")
            print(f"Dataset Description: {descriptions.dataset_description}")
            print(f"\nColumn Updates:")
            for col_name, update in column_updates.items():
                print(f"\n  {col_name}:")
                print(f"    Description: {update['description']}")
                if 'custom_metadata' in update:
                    print(f"    Custom Metadata: {update['custom_metadata']}")
        else:
            # Apply using Foundry SDK
            if self.foundry_sdk_client is None:
                print_error("Foundry SDK client not configured")
                print_info("To apply changes, you need to install foundry_sdk:")
                print_info("  pip install foundry-platform-sdk")
                print_info("\nOr use --dry-run to preview changes")
                print_info("\nGenerated updates:")
                print(json.dumps(column_updates, indent=2))
                return

            try:
                # Use DatasetSchemaUpdater to apply changes
                updater = DatasetSchemaUpdater(self.foundry_sdk_client)

                updater.update_schema_with_descriptions(
                    dataset_rid=dataset_rid,
                    column_updates=column_updates,
                    branch_name=branch_name
                )

                print_success(f"✓ Successfully updated schema for {descriptions.dataset_name}")

            except Exception as e:
                print_error(f"Failed to apply descriptions: {e}")
                print_info("Generated updates that failed to apply:")
                print(json.dumps(column_updates, indent=2))
                raise


# CLI Commands

def cmd_describe_dataset(args):
    """Generate descriptions for a single dataset"""
    print_header("Generate Dataset Descriptions")

    # Load Foundry config
    config = FoundryConfig.load_config()
    if not config:
        print_error("Not configured. Run: foundry-cli configure")
        sys.exit(1)

    # Initialize clients
    foundry_client = FoundryClient(config['hostname'], config['token'])

    # Check for Claude API key
    api_key = args.api_key or os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print_error("Claude API key required. Set ANTHROPIC_API_KEY environment variable or use --api-key")
        sys.exit(1)

    llm_generator = LLMDescriptionGenerator(api_key)

    print_info(f"Dataset RID: {args.dataset_rid}")

    # Get dataset schema
    dataset_info = foundry_client.get_dataset_schema(args.dataset_rid)
    if not dataset_info:
        print_error("Failed to retrieve dataset schema")
        sys.exit(1)

    # Prepare column info
    schema = dataset_info.get('schema', {})
    fields = schema.get('fields', []) if isinstance(schema, dict) else schema

    columns = []
    for field in fields:
        columns.append({
            'name': field.get('name'),
            'type': field.get('type'),
            'nullable': field.get('nullable', True)
        })

    # Generate descriptions
    descriptions = llm_generator.generate_dataset_descriptions(
        dataset_name=dataset_info['name'],
        dataset_path=dataset_info.get('path', ''),
        columns=columns,
        sample_data=None,  # TODO: Add sample data fetching
        context=args.context
    )

    descriptions.dataset_rid = args.dataset_rid

    # Save to file
    output_path = Path(args.output) if args.output else Path(f"{dataset_info['name']}_descriptions.json")

    output_data = {
        'dataset_rid': descriptions.dataset_rid,
        'dataset_name': descriptions.dataset_name,
        'dataset_description': descriptions.dataset_description,
        'column_descriptions': descriptions.column_descriptions,
        'custom_metadata': descriptions.custom_metadata
    }

    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=2)

    print_success(f"\nDescriptions saved to: {output_path}")

    # Print summary
    print_header("Generated Descriptions")
    print(f"Dataset: {descriptions.dataset_name}")
    print(f"Description: {descriptions.dataset_description}")
    print(f"\nColumns ({len(descriptions.column_descriptions)}):")

    for col_name, desc in descriptions.column_descriptions.items():
        print(f"\n  {col_name}:")
        print(f"    {desc}")
        if col_name in descriptions.custom_metadata:
            metadata = descriptions.custom_metadata[col_name]
            print(f"    Metadata: {metadata}")


def cmd_describe_folder(args):
    """Generate descriptions for all datasets in a folder"""
    print_header("Generate Descriptions for Folder")

    # Load Foundry config
    config = FoundryConfig.load_config()
    if not config:
        print_error("Not configured. Run: foundry-cli configure")
        sys.exit(1)

    # Initialize clients
    foundry_client = FoundryClient(config['hostname'], config['token'])

    # Check for Claude API key
    api_key = args.api_key or os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print_error("Claude API key required. Set ANTHROPIC_API_KEY environment variable or use --api-key")
        sys.exit(1)

    llm_generator = LLMDescriptionGenerator(api_key)

    print_info(f"Folder RID: {args.folder_rid}")

    # Discover datasets
    print_info("Step 1: Discovering datasets...")
    dataset_infos = foundry_client.list_datasets_in_folder(args.folder_rid)

    if not dataset_infos:
        print_warning("No datasets found")
        return

    print_success(f"Found {len(dataset_infos)} datasets")

    # Generate descriptions for each dataset
    all_descriptions = []

    for i, ds_info in enumerate(dataset_infos, 1):
        print(f"\n{'='*80}")
        print(f"Processing dataset {i}/{len(dataset_infos)}: {ds_info['name']}")
        print(f"{'='*80}")

        # Get schema
        schema_info = foundry_client.get_dataset_schema(ds_info['rid'])
        if not schema_info:
            print_warning(f"Failed to get schema for {ds_info['name']}, skipping")
            continue

        # Prepare columns
        schema = schema_info.get('schema', {})
        fields = schema.get('fields', []) if isinstance(schema, dict) else schema

        columns = []
        for field in fields:
            columns.append({
                'name': field.get('name'),
                'type': field.get('type'),
                'nullable': field.get('nullable', True)
            })

        # Generate descriptions
        try:
            descriptions = llm_generator.generate_dataset_descriptions(
                dataset_name=schema_info['name'],
                dataset_path=schema_info.get('path', ''),
                columns=columns,
                sample_data=None,
                context=args.context
            )

            descriptions.dataset_rid = ds_info['rid']
            all_descriptions.append(descriptions)

            print_success(f"✓ Generated descriptions for {schema_info['name']}")

        except Exception as e:
            print_error(f"Failed to generate descriptions for {ds_info['name']}: {e}")
            continue

    # Save all descriptions
    output_path = Path(args.output) if args.output else Path("folder_descriptions.json")

    output_data = {
        'folder_rid': args.folder_rid,
        'datasets': [
            {
                'dataset_rid': desc.dataset_rid,
                'dataset_name': desc.dataset_name,
                'dataset_description': desc.dataset_description,
                'column_descriptions': desc.column_descriptions,
                'custom_metadata': desc.custom_metadata
            }
            for desc in all_descriptions
        ]
    }

    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=2)

    print_success(f"\n{'='*80}")
    print_success(f"All descriptions saved to: {output_path}")
    print_success(f"Total datasets processed: {len(all_descriptions)}/{len(dataset_infos)}")


def cmd_apply_descriptions(args):
    """Apply descriptions from JSON file to Foundry"""
    print_header("Apply Descriptions to Foundry")

    # Load descriptions file
    descriptions_path = Path(args.descriptions_file)
    if not descriptions_path.exists():
        print_error(f"Descriptions file not found: {descriptions_path}")
        sys.exit(1)

    with open(descriptions_path, 'r') as f:
        descriptions_data = json.load(f)

    # Load Foundry config
    config = FoundryConfig.load_config()
    if not config:
        print_error("Not configured. Run: foundry-cli configure")
        sys.exit(1)

    # Try to initialize Foundry SDK client for actual updates
    foundry_sdk_client = None
    if not args.dry_run:
        try:
            from foundry_sdk import FoundryClient as SDKClient, UserTokenAuth

            print_info("Initializing Foundry SDK client...")
            foundry_sdk_client = SDKClient(
                auth=UserTokenAuth(config['token']),
                hostname=config['hostname']
            )
            print_success("✓ Foundry SDK client initialized")

        except ImportError:
            print_warning("foundry_sdk not installed - running in dry-run mode")
            print_info("To actually apply changes, install: pip install foundry-platform-sdk")
            args.dry_run = True

    # Initialize updater
    updater = FoundryDescriptionUpdater(foundry_sdk_client)

    # Handle single dataset or folder
    if 'datasets' in descriptions_data:
        # Folder mode
        datasets = descriptions_data['datasets']
        print_info(f"Applying descriptions to {len(datasets)} datasets")

        for dataset in datasets:
            desc = DatasetDescription(
                dataset_rid=dataset['dataset_rid'],
                dataset_name=dataset['dataset_name'],
                dataset_description=dataset['dataset_description'],
                column_descriptions=dataset['column_descriptions'],
                custom_metadata=dataset.get('custom_metadata', {})
            )

            updater.apply_descriptions(
                dataset_rid=desc.dataset_rid,
                descriptions=desc,
                branch_name=args.branch,
                dry_run=args.dry_run
            )
    else:
        # Single dataset mode
        desc = DatasetDescription(
            dataset_rid=descriptions_data['dataset_rid'],
            dataset_name=descriptions_data['dataset_name'],
            dataset_description=descriptions_data['dataset_description'],
            column_descriptions=descriptions_data['column_descriptions'],
            custom_metadata=descriptions_data.get('custom_metadata', {})
        )

        updater.apply_descriptions(
            dataset_rid=desc.dataset_rid,
            descriptions=desc,
            branch_name=args.branch,
            dry_run=args.dry_run
        )

    if args.dry_run:
        print_warning("\nDRY RUN completed - no changes were made")
        print_info("Remove --dry-run flag to apply changes")
    else:
        print_success("\nDescriptions applied successfully!")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Foundry Dataset Description Generator (LLM-Powered)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Set up Claude API key
  export ANTHROPIC_API_KEY="sk-ant-..."

  # Generate descriptions for a single dataset
  foundry-describe describe-dataset ri.foundry.main.dataset.abc123... -o descriptions.json

  # Generate descriptions for all datasets in a folder
  foundry-describe describe-folder ri.foundry.main.folder.xyz789... -o folder_descriptions.json

  # Add domain context for better descriptions
  foundry-describe describe-folder ri.foundry.main.folder.xyz789... \\
    --context "Supply chain data for automotive parts manufacturing"

  # Apply descriptions to Foundry (dry-run first)
  foundry-describe apply descriptions.json --dry-run

  # Apply for real
  foundry-describe apply descriptions.json
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Describe dataset
    p_describe = subparsers.add_parser('describe-dataset', help='Generate descriptions for a single dataset')
    p_describe.add_argument('dataset_rid', help='Dataset RID')
    p_describe.add_argument('-o', '--output', help='Output JSON file')
    p_describe.add_argument('--api-key', help='Claude API key (or set ANTHROPIC_API_KEY env var)')
    p_describe.add_argument('--context', help='Additional context about the data domain')

    # Describe folder
    p_folder = subparsers.add_parser('describe-folder', help='Generate descriptions for all datasets in folder')
    p_folder.add_argument('folder_rid', help='Folder RID')
    p_folder.add_argument('-o', '--output', help='Output JSON file')
    p_folder.add_argument('--api-key', help='Claude API key (or set ANTHROPIC_API_KEY env var)')
    p_folder.add_argument('--context', help='Additional context about the data domain')

    # Apply descriptions
    p_apply = subparsers.add_parser('apply', help='Apply descriptions to Foundry')
    p_apply.add_argument('descriptions_file', help='JSON file with descriptions')
    p_apply.add_argument('--branch', default='master', help='Branch name (default: master)')
    p_apply.add_argument('--dry-run', action='store_true', help='Preview changes without applying')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Dispatch commands
    commands = {
        'describe-dataset': cmd_describe_dataset,
        'describe-folder': cmd_describe_folder,
        'apply': cmd_apply_descriptions,
    }

    handler = commands.get(args.command)
    if handler:
        handler(args)
    else:
        print_error(f"Unknown command: {args.command}")
        sys.exit(1)


if __name__ == '__main__':
    main()
