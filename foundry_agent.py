#!/usr/bin/env python3
"""
Foundry Agent - Interactive CSV Upload & Ontology Sync
Interactive conversational agent for uploading CSVs to Foundry and syncing ontologies.

Features:
- Discovers CSVs in a directory
- Analyzes schemas and infers types
- Creates Foundry folder structure
- Uploads datasets with transactions
- Auto-syncs ontology with new datasets
- Persists RIDs across sessions
"""

import argparse
import sys
import os
from pathlib import Path
from typing import List, Dict, Optional, Any
from foundry_platform_sdk import FoundryClient
from foundry_uploader import FoundryUploader
from foundry_state_manager import FoundryStateManager
from csv_schema_analyzer import CSVSchemaAnalyzer
from ontology_sync import OntologySynchronizer


class FoundryAgent:
    """Interactive agent for Foundry CSV uploads and ontology sync."""

    def __init__(self, foundry_client: Optional[FoundryClient] = None):
        """Initialize agent.

        Args:
            foundry_client: Foundry Platform SDK client (optional, will use default if not provided)
        """
        self.client = foundry_client
        self.state_manager = FoundryStateManager()
        self.uploader = None
        self.syncer = None

        if self.client:
            self.uploader = FoundryUploader(self.client, self.state_manager)

    def _init_client(self):
        """Initialize Foundry client if not already initialized."""
        if not self.client:
            print("Initializing Foundry client...")
            # Client initialization depends on environment/config
            # Users should have run: foundry-cli configure
            self.client = FoundryClient()
            self.uploader = FoundryUploader(self.client, self.state_manager)

    def discover_csvs(self, directory: str) -> List[str]:
        """Discover all CSV files in a directory.

        Args:
            directory: Directory to search

        Returns:
            List of CSV file paths
        """
        dir_path = Path(directory)
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")

        csv_files = list(dir_path.glob("*.csv"))
        return [str(f) for f in csv_files]

    def analyze_csvs(self, csv_files: List[str]) -> Dict[str, Dict]:
        """Analyze multiple CSV files.

        Args:
            csv_files: List of CSV file paths

        Returns:
            Dict mapping CSV files to their analysis results
        """
        results = {}

        print(f"\n📊 Analyzing {len(csv_files)} CSV files...")
        print("=" * 60)

        for csv_file in csv_files:
            csv_path = Path(csv_file)
            print(f"\n{csv_path.name}")

            try:
                analyzer = CSVSchemaAnalyzer(csv_file)
                schema = analyzer.analyze()

                print(f"  Rows: {schema['total_rows']:,}")
                print(f"  Columns: {len(schema['columns'])}")

                if schema['primary_key']:
                    print(f"  Primary Key: {schema['primary_key']['column']} (confidence: {schema['primary_key']['confidence']})")

                if schema['foreign_keys']:
                    print(f"  Foreign Keys: {len(schema['foreign_keys'])} detected")

                results[csv_file] = schema

            except Exception as e:
                print(f"  ✗ Analysis failed: {e}")
                results[csv_file] = {"error": str(e)}

        return results

    def interactive_upload(self, csv_dir: str, ontology_file: Optional[str] = None):
        """Interactive mode for uploading CSVs and syncing ontology.

        Args:
            csv_dir: Directory containing CSV files
            ontology_file: Optional ontology file to sync
        """
        print("🚀 Foundry Agent - Interactive CSV Upload")
        print("=" * 60)

        # Initialize client
        self._init_client()

        # Step 1: Discover CSVs
        csv_files = self.discover_csvs(csv_dir)

        if not csv_files:
            print(f"\n❌ No CSV files found in {csv_dir}")
            return

        print(f"\n✓ Found {len(csv_files)} CSV files:")
        for i, csv_file in enumerate(csv_files, 1):
            print(f"  {i}. {Path(csv_file).name}")

        # Step 2: Analyze CSVs
        schemas = self.analyze_csvs(csv_files)

        # Step 3: Ask about target Foundry structure
        print("\n" + "=" * 60)
        print("📁 Target Foundry Structure")
        print("=" * 60)

        parent_folder_rid = input("\nEnter parent folder RID (or press Enter to create new): ").strip()

        if not parent_folder_rid:
            folder_name = input("Enter new folder name: ").strip()
            if folder_name:
                parent_folder_rid = self.uploader.create_folder(folder_name)
            else:
                print("❌ Folder RID or name required")
                return

        # Step 4: Preview upload plan
        print("\n" + "=" * 60)
        print("📋 Upload Plan Preview")
        print("=" * 60)

        for csv_file in csv_files:
            csv_path = Path(csv_file)
            dataset_name = csv_path.stem
            schema = schemas.get(csv_file, {})

            if "error" in schema:
                print(f"\n❌ {dataset_name}: Analysis failed")
                continue

            print(f"\n{dataset_name}")
            print(f"  CSV: {csv_path.name}")
            print(f"  Rows: {schema.get('total_rows', 0):,}")
            print(f"  Columns: {len(schema.get('columns', []))}")

            if schema.get('primary_key'):
                print(f"  Primary Key: {schema['primary_key']['column']}")

        # Step 5: Confirm upload
        print("\n" + "=" * 60)
        confirm = input("\nProceed with upload? [y/N]: ").strip().lower()

        if confirm != 'y':
            print("❌ Upload cancelled")
            return

        # Step 6: Upload CSVs
        print("\n" + "=" * 60)
        print("⬆️  Uploading CSVs to Foundry...")
        print("=" * 60)

        results = self.uploader.batch_upload_csvs(csv_files, parent_folder_rid)

        # Step 7: Sync ontology (if provided)
        if ontology_file and results["successful"]:
            print("\n" + "=" * 60)
            print("🔄 Syncing Ontology...")
            print("=" * 60)

            confirm_sync = input("\nSync ontology with uploaded datasets? [y/N]: ").strip().lower()

            if confirm_sync == 'y':
                self.sync_ontology(ontology_file, results["successful"])

        # Step 8: Show summary
        self.show_summary(results)

    def sync_ontology(self, ontology_file: str, upload_results: List[Dict]):
        """Sync ontology with uploaded datasets.

        Args:
            ontology_file: Path to ontology file
            upload_results: List of successful upload results
        """
        try:
            syncer = OntologySynchronizer(ontology_file, self.state_manager)

            dataset_names = [r["dataset_name"] for r in upload_results]
            csv_files = {r["dataset_name"]: r["csv_file"] for r in upload_results}

            sync_results = syncer.sync_multiple_datasets(dataset_names, csv_files)
            syncer.commit_changes()

            print("\n✓ Ontology sync complete")

        except Exception as e:
            print(f"\n✗ Ontology sync failed: {e}")

    def show_summary(self, results: Dict):
        """Show upload summary.

        Args:
            results: Upload results from batch_upload_csvs
        """
        print("\n" + "=" * 60)
        print("📊 Upload Summary")
        print("=" * 60)

        print(f"\nTotal: {results['total']}")
        print(f"Successful: {len(results['successful'])}")
        print(f"Failed: {len(results['failed'])}")

        if results["successful"]:
            print("\n✓ Successful uploads:")
            for r in results["successful"]:
                print(f"  {r['dataset_name']}: {r['row_count']:,} rows")
                print(f"    RID: {r['dataset_rid']}")

        if results["failed"]:
            print("\n✗ Failed uploads:")
            for r in results["failed"]:
                print(f"  {r['dataset_name']}: {r['error']}")

        # Show state summary
        print("\n" + "=" * 60)
        print(self.state_manager.get_summary())

    def auto_mode(self, csv_dir: str, ontology_file: str, parent_folder_rid: str):
        """Automatic mode - upload all CSVs and sync ontology without prompts.

        Args:
            csv_dir: Directory containing CSV files
            ontology_file: Ontology file to sync
            parent_folder_rid: Parent folder RID for datasets
        """
        print("🤖 Foundry Agent - Automatic Mode")
        print("=" * 60)

        self._init_client()

        # Discover and analyze
        csv_files = self.discover_csvs(csv_dir)
        print(f"\n✓ Found {len(csv_files)} CSV files")

        if not csv_files:
            print("❌ No CSV files found")
            return

        # Upload
        results = self.uploader.batch_upload_csvs(csv_files, parent_folder_rid)

        # Sync ontology
        if results["successful"]:
            self.sync_ontology(ontology_file, results["successful"])

        # Summary
        self.show_summary(results)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Foundry Agent - Interactive CSV Upload & Ontology Sync",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  foundry-agent --csv-dir ./data --ontology my_ontology.json

  # Automatic mode
  foundry-agent --csv-dir ./data --ontology my_ontology.json \\
                --parent-folder ri.foundry.main.folder.abc... --auto

  # Just show CSV analysis
  foundry-agent --csv-dir ./data --analyze-only

  # Show state summary
  foundry-agent --summary
        """
    )

    parser.add_argument(
        '--csv-dir',
        help='Directory containing CSV files'
    )

    parser.add_argument(
        '--ontology',
        help='Ontology file to sync (optional)'
    )

    parser.add_argument(
        '--parent-folder',
        help='Parent folder RID for datasets'
    )

    parser.add_argument(
        '--auto',
        action='store_true',
        help='Automatic mode (no prompts)'
    )

    parser.add_argument(
        '--analyze-only',
        action='store_true',
        help='Only analyze CSVs, do not upload'
    )

    parser.add_argument(
        '--summary',
        action='store_true',
        help='Show current state summary'
    )

    args = parser.parse_args()

    # Create agent
    agent = FoundryAgent()

    # Handle different modes
    if args.summary:
        print(agent.state_manager.get_summary())
        return

    if args.analyze_only:
        if not args.csv_dir:
            print("❌ --csv-dir required for analysis")
            sys.exit(1)

        csv_files = agent.discover_csvs(args.csv_dir)
        agent.analyze_csvs(csv_files)
        return

    if args.auto:
        if not all([args.csv_dir, args.ontology, args.parent_folder]):
            print("❌ --csv-dir, --ontology, and --parent-folder required for auto mode")
            sys.exit(1)

        agent.auto_mode(args.csv_dir, args.ontology, args.parent_folder)
        return

    # Interactive mode
    if not args.csv_dir:
        print("❌ --csv-dir required")
        print("Run with --help for usage information")
        sys.exit(1)

    agent.interactive_upload(args.csv_dir, args.ontology)


if __name__ == "__main__":
    main()
