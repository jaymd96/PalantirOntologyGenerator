#!/usr/bin/env python3
"""
Ontology Synchronizer
Automatically updates ontology files with datasets uploaded via foundry_agent.

Integrates with:
- ontology_editor.py for transactional updates
- csv_schema_analyzer.py for property generation
- foreign_key_analyzer.py for relationship inference
- foundry_state_manager.py for RID tracking
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from ontology_editor import OntologyEditor
from csv_schema_analyzer import CSVSchemaAnalyzer
from foreign_key_analyzer import ForeignKeyAnalyzer
from foundry_state_manager import FoundryStateManager


class OntologySynchronizer:
    """Synchronizes Foundry datasets with ontology definitions."""

    def __init__(self, ontology_file: str, state_manager: Optional[FoundryStateManager] = None):
        """Initialize synchronizer.

        Args:
            ontology_file: Path to ontology JSON file
            state_manager: State manager for RID tracking
        """
        self.ontology_file = Path(ontology_file)
        self.state_manager = state_manager or FoundryStateManager()
        self.editor = OntologyEditor(str(self.ontology_file))

        # Load ontology to detect shortcode
        with open(self.ontology_file, 'r') as f:
            self.ontology = json.load(f)

        # Detect shortcode from existing object types
        self.shortcode = self._detect_shortcode()

    def _detect_shortcode(self) -> Optional[str]:
        """Detect ontology shortcode from existing object types."""
        if "objectTypes" in self.ontology and self.ontology["objectTypes"]:
            first_object_type = self.ontology["objectTypes"][0]
            if "apiName" in first_object_type:
                api_name = first_object_type["apiName"]
                if "." in api_name:
                    return api_name.split(".")[0]
        return None

    def sync_dataset(self, dataset_name: str, csv_file: str,
                    auto_properties: bool = True,
                    auto_relationships: bool = True) -> Dict[str, Any]:
        """Sync a single dataset to the ontology.

        Args:
            dataset_name: Dataset name
            csv_file: Source CSV file path
            auto_properties: Whether to auto-generate properties
            auto_relationships: Whether to auto-detect relationships

        Returns:
            Dict with sync results
        """
        print(f"🔄 Syncing dataset to ontology: {dataset_name}")

        # Get dataset RID from state
        dataset_info = self.state_manager.get_dataset(dataset_name)
        if not dataset_info:
            raise ValueError(f"Dataset '{dataset_name}' not found in state")

        dataset_rid = dataset_info["rid"]

        # Analyze CSV schema
        print(f"  Analyzing CSV schema...")
        analyzer = CSVSchemaAnalyzer(csv_file)
        schema = analyzer.analyze()

        # Determine primary key
        primary_key = None
        if schema["primary_key"]:
            primary_key = schema["primary_key"]["column"]
            print(f"  Primary key: {primary_key}")
        else:
            # Default to 'id' or first column
            primary_key = "id" if "id" in [c["name"] for c in schema["columns"]] else schema["columns"][0]["name"]
            print(f"  Primary key (default): {primary_key}")

        # Add object type
        print(f"  Adding object type: {dataset_name}")
        object_type_id = self.editor.add_object_type(
            name=dataset_name,
            primary_key=primary_key,
            backing_dataset_rid=dataset_rid
        )

        result = {
            "dataset_name": dataset_name,
            "dataset_rid": dataset_rid,
            "object_type_id": object_type_id,
            "properties_added": 0,
            "relationships_added": 0
        }

        # Add properties
        if auto_properties:
            print(f"  Adding properties...")
            properties = analyzer.get_ontology_properties()

            for prop in properties:
                try:
                    self.editor.add_property(
                        object_type_name=dataset_name,
                        property_name=prop["name"],
                        property_type=prop["type"],
                        display_name=prop["display_name"],
                        searchable=prop["searchable"],
                        sortable=prop["sortable"],
                        column_name=prop["source_column"]
                    )
                    result["properties_added"] += 1
                except Exception as e:
                    print(f"    ⚠️  Failed to add property '{prop['name']}': {e}")

            print(f"  ✓ Added {result['properties_added']} properties")

        return result

    def sync_multiple_datasets(self, dataset_names: List[str],
                              csv_files: Dict[str, str],
                              auto_relationships: bool = True) -> Dict[str, Any]:
        """Sync multiple datasets and infer relationships between them.

        Args:
            dataset_names: List of dataset names
            csv_files: Dict mapping dataset names to CSV file paths
            auto_relationships: Whether to auto-detect relationships

        Returns:
            Dict with sync results
        """
        print(f"🔄 Syncing {len(dataset_names)} datasets to ontology")
        print("=" * 60)

        results = {
            "datasets_synced": [],
            "relationships_added": [],
            "errors": []
        }

        # Sync each dataset
        for dataset_name in dataset_names:
            csv_file = csv_files.get(dataset_name)
            if not csv_file:
                print(f"⚠️  No CSV file for dataset '{dataset_name}', skipping")
                continue

            try:
                result = self.sync_dataset(
                    dataset_name=dataset_name,
                    csv_file=csv_file,
                    auto_properties=True,
                    auto_relationships=False  # Do relationships separately
                )
                results["datasets_synced"].append(result)
            except Exception as e:
                print(f"✗ Failed to sync dataset '{dataset_name}': {e}")
                results["errors"].append({
                    "dataset": dataset_name,
                    "error": str(e)
                })

        # Infer and add relationships
        if auto_relationships and len(results["datasets_synced"]) > 1:
            print("\n" + "=" * 60)
            print("🔗 Inferring relationships between datasets...")

            try:
                relationships = self._infer_relationships(dataset_names, csv_files)
                for rel in relationships:
                    try:
                        self.editor.add_relationship(
                            from_object_type=rel["from_dataset"],
                            to_object_type=rel["to_dataset"],
                            relationship_name=rel["name"]
                        )
                        results["relationships_added"].append(rel)
                        print(f"  ✓ Added: {rel['from_dataset']} → {rel['to_dataset']} ({rel['name']})")
                    except Exception as e:
                        print(f"  ✗ Failed to add relationship: {e}")

            except Exception as e:
                print(f"✗ Relationship inference failed: {e}")

        # Summary
        print("\n" + "=" * 60)
        print("✓ Sync complete:")
        print(f"  Datasets synced: {len(results['datasets_synced'])}")
        print(f"  Relationships added: {len(results['relationships_added'])}")
        print(f"  Errors: {len(results['errors'])}")

        # Update state
        self.state_manager.update_ontology_sync(
            ontology_file=str(self.ontology_file),
            synced_datasets=dataset_names
        )

        return results

    def _infer_relationships(self, dataset_names: List[str],
                            csv_files: Dict[str, str]) -> List[Dict[str, Any]]:
        """Infer relationships between datasets using foreign key analysis.

        Args:
            dataset_names: List of dataset names
            csv_files: Dict mapping dataset names to CSV files

        Returns:
            List of relationship definitions
        """
        # Prepare dataset info for foreign key analyzer
        datasets = []
        for dataset_name in dataset_names:
            csv_file = csv_files.get(dataset_name)
            if not csv_file:
                continue

            # Analyze schema
            analyzer = CSVSchemaAnalyzer(csv_file)
            schema = analyzer.analyze()

            datasets.append({
                "name": dataset_name,
                "columns": [col["name"] for col in schema["columns"]],
                "foreign_keys": schema["foreign_keys"]
            })

        # Use foreign key analyzer
        fk_analyzer = ForeignKeyAnalyzer(datasets)
        inferred_relationships = fk_analyzer.infer_relationships()

        # Filter to HIGH and VERY_HIGH confidence only
        high_confidence = [
            rel for rel in inferred_relationships
            if rel.get("confidence") in ["HIGH", "VERY_HIGH"]
        ]

        # Convert to ontology relationship format
        relationships = []
        for rel in high_confidence:
            relationships.append({
                "name": self._generate_relationship_name(rel["from_dataset"], rel["to_dataset"]),
                "from_dataset": rel["from_dataset"],
                "to_dataset": rel["to_dataset"],
                "from_column": rel.get("from_column"),
                "to_column": rel.get("to_column"),
                "confidence": rel["confidence"]
            })

        return relationships

    def _generate_relationship_name(self, from_dataset: str, to_dataset: str) -> str:
        """Generate a relationship name from dataset names.

        Args:
            from_dataset: Source dataset name
            to_dataset: Target dataset name

        Returns:
            Relationship name (e.g., "orders_to_customers")
        """
        from_lower = from_dataset.lower()
        to_lower = to_dataset.lower()
        return f"{from_lower}_to_{to_lower}"

    def commit_changes(self):
        """Commit ontology changes."""
        print(f"\n💾 Committing changes to {self.ontology_file}...")
        self.editor.save()
        print(f"✓ Ontology updated")

    def get_sync_preview(self, dataset_name: str, csv_file: str) -> str:
        """Preview what would be added to ontology (dry-run).

        Args:
            dataset_name: Dataset name
            csv_file: CSV file path

        Returns:
            Human-readable preview
        """
        # Analyze CSV
        analyzer = CSVSchemaAnalyzer(csv_file)
        schema = analyzer.analyze()
        properties = analyzer.get_ontology_properties()

        lines = []
        lines.append(f"📋 Ontology Sync Preview: {dataset_name}")
        lines.append("=" * 60)

        # Object type
        primary_key = schema["primary_key"]["column"] if schema["primary_key"] else "id"
        dataset_info = self.state_manager.get_dataset(dataset_name)
        dataset_rid = dataset_info["rid"] if dataset_info else "Unknown"

        lines.append(f"Object Type:")
        lines.append(f"  Name: {dataset_name}")
        lines.append(f"  Primary Key: {primary_key}")
        lines.append(f"  Backing Dataset: {dataset_rid}")
        lines.append("")

        # Properties
        lines.append(f"Properties ({len(properties)}):")
        for prop in properties:
            flags = []
            if prop["searchable"]:
                flags.append("searchable")
            if prop["sortable"]:
                flags.append("sortable")
            flags_str = f" [{', '.join(flags)}]" if flags else ""

            lines.append(f"  {prop['name']}: {prop['type']}{flags_str}")
        lines.append("")

        # Foreign keys
        if schema["foreign_keys"]:
            lines.append(f"Potential Relationships ({len(schema['foreign_keys'])}):")
            for fk in schema["foreign_keys"]:
                lines.append(f"  {fk['column']} → {fk['target_dataset']} [{fk['confidence']}]")
        else:
            lines.append("Potential Relationships: None detected")

        return "\n".join(lines)


# CLI for testing
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python ontology_sync.py <ontology_file> <command> [args]")
        print("\nCommands:")
        print("  preview <dataset_name> <csv_file>  - Preview sync changes")
        print("  sync <dataset_name> <csv_file>     - Sync single dataset")
        sys.exit(1)

    ontology_file = sys.argv[1]
    command = sys.argv[2]

    syncer = OntologySynchronizer(ontology_file)

    if command == "preview" and len(sys.argv) >= 5:
        dataset_name = sys.argv[3]
        csv_file = sys.argv[4]
        print(syncer.get_sync_preview(dataset_name, csv_file))

    elif command == "sync" and len(sys.argv) >= 5:
        dataset_name = sys.argv[3]
        csv_file = sys.argv[4]
        result = syncer.sync_dataset(dataset_name, csv_file)
        syncer.commit_changes()
        print(f"\n✓ Synced: {result['properties_added']} properties added")

    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
