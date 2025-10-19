#!/usr/bin/env python3
"""
Foundry State Manager
Manages RID persistence and session state for Foundry operations.

Similar to transaction_manager.py but for tracking:
- Dataset RIDs
- Folder/Project RIDs
- CSV-to-dataset mappings
- Upload history
- Ontology sync status
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any


class FoundryStateManager:
    """Manages persistent state for Foundry operations."""

    STATE_FILE = ".foundry-state.json"

    def __init__(self, state_dir: str = "."):
        """Initialize state manager.

        Args:
            state_dir: Directory to store state file (default: current directory)
        """
        self.state_dir = Path(state_dir)
        self.state_file = self.state_dir / self.STATE_FILE
        self.state = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        """Load state from file or create new state."""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"⚠️  Warning: Could not parse {self.STATE_FILE}, starting fresh")
                return self._create_empty_state()
        return self._create_empty_state()

    def _create_empty_state(self) -> Dict[str, Any]:
        """Create empty state structure."""
        return {
            "version": "1.0",
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "datasets": {},
            "folders": {},
            "projects": {},
            "csv_mappings": {},
            "upload_history": [],
            "ontology_sync": {
                "last_sync": None,
                "ontology_file": None,
                "synced_datasets": []
            }
        }

    def _save_state(self):
        """Persist state to file."""
        self.state["last_updated"] = datetime.now().isoformat()
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2)

    # Dataset operations

    def add_dataset(self, name: str, rid: str, csv_file: Optional[str] = None,
                   schema: Optional[Dict] = None, parent_folder_rid: Optional[str] = None):
        """Register a dataset in state.

        Args:
            name: Dataset name
            rid: Dataset RID
            csv_file: Source CSV file path (if applicable)
            schema: Dataset schema definition
            parent_folder_rid: Parent folder RID
        """
        self.state["datasets"][name] = {
            "rid": rid,
            "csv_file": csv_file,
            "schema": schema,
            "parent_folder_rid": parent_folder_rid,
            "created_at": datetime.now().isoformat()
        }

        if csv_file:
            self.state["csv_mappings"][csv_file] = {
                "dataset_name": name,
                "dataset_rid": rid
            }

        self._save_state()

    def get_dataset(self, name: str) -> Optional[Dict[str, Any]]:
        """Get dataset info by name."""
        return self.state["datasets"].get(name)

    def get_dataset_rid(self, name: str) -> Optional[str]:
        """Get dataset RID by name."""
        dataset = self.get_dataset(name)
        return dataset["rid"] if dataset else None

    def get_all_datasets(self) -> Dict[str, Dict[str, Any]]:
        """Get all registered datasets."""
        return self.state["datasets"]

    # Folder operations

    def add_folder(self, name: str, rid: str, parent_folder_rid: Optional[str] = None):
        """Register a folder in state.

        Args:
            name: Folder name
            rid: Folder RID
            parent_folder_rid: Parent folder RID
        """
        self.state["folders"][name] = {
            "rid": rid,
            "parent_folder_rid": parent_folder_rid,
            "created_at": datetime.now().isoformat()
        }
        self._save_state()

    def get_folder(self, name: str) -> Optional[Dict[str, Any]]:
        """Get folder info by name."""
        return self.state["folders"].get(name)

    def get_folder_rid(self, name: str) -> Optional[str]:
        """Get folder RID by name."""
        folder = self.get_folder(name)
        return folder["rid"] if folder else None

    # Project operations

    def add_project(self, name: str, rid: str):
        """Register a project in state.

        Args:
            name: Project name
            rid: Project RID
        """
        self.state["projects"][name] = {
            "rid": rid,
            "created_at": datetime.now().isoformat()
        }
        self._save_state()

    def get_project(self, name: str) -> Optional[Dict[str, Any]]:
        """Get project info by name."""
        return self.state["projects"].get(name)

    def get_project_rid(self, name: str) -> Optional[str]:
        """Get project RID by name."""
        project = self.get_project(name)
        return project["rid"] if project else None

    # CSV mapping operations

    def get_csv_mapping(self, csv_file: str) -> Optional[Dict[str, str]]:
        """Get dataset mapping for a CSV file."""
        return self.state["csv_mappings"].get(csv_file)

    def is_csv_uploaded(self, csv_file: str) -> bool:
        """Check if CSV has been uploaded."""
        return csv_file in self.state["csv_mappings"]

    # Upload history

    def add_upload_record(self, csv_file: str, dataset_name: str,
                         dataset_rid: str, row_count: int,
                         status: str = "success", error: Optional[str] = None):
        """Record an upload operation.

        Args:
            csv_file: Source CSV file
            dataset_name: Target dataset name
            dataset_rid: Target dataset RID
            row_count: Number of rows uploaded
            status: Upload status (success/failed)
            error: Error message if failed
        """
        self.state["upload_history"].append({
            "csv_file": csv_file,
            "dataset_name": dataset_name,
            "dataset_rid": dataset_rid,
            "row_count": row_count,
            "status": status,
            "error": error,
            "timestamp": datetime.now().isoformat()
        })
        self._save_state()

    def get_upload_history(self, csv_file: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get upload history, optionally filtered by CSV file."""
        if csv_file:
            return [r for r in self.state["upload_history"] if r["csv_file"] == csv_file]
        return self.state["upload_history"]

    # Ontology sync operations

    def update_ontology_sync(self, ontology_file: str, synced_datasets: List[str]):
        """Update ontology sync status.

        Args:
            ontology_file: Path to ontology file
            synced_datasets: List of dataset names synced to ontology
        """
        self.state["ontology_sync"]["last_sync"] = datetime.now().isoformat()
        self.state["ontology_sync"]["ontology_file"] = ontology_file
        self.state["ontology_sync"]["synced_datasets"] = synced_datasets
        self._save_state()

    def get_ontology_sync_status(self) -> Dict[str, Any]:
        """Get ontology sync status."""
        return self.state["ontology_sync"]

    def is_dataset_synced(self, dataset_name: str) -> bool:
        """Check if dataset has been synced to ontology."""
        return dataset_name in self.state["ontology_sync"]["synced_datasets"]

    # State management

    def clear_state(self):
        """Clear all state and start fresh."""
        self.state = self._create_empty_state()
        self._save_state()

    def export_state(self, output_file: str):
        """Export state to a different file."""
        with open(output_file, 'w') as f:
            json.dump(self.state, f, indent=2)

    def get_summary(self) -> str:
        """Get a human-readable summary of current state."""
        lines = []
        lines.append("📊 Foundry State Summary")
        lines.append("=" * 60)
        lines.append(f"Created: {self.state['created_at']}")
        lines.append(f"Last Updated: {self.state['last_updated']}")
        lines.append("")
        lines.append(f"Datasets: {len(self.state['datasets'])}")
        lines.append(f"Folders: {len(self.state['folders'])}")
        lines.append(f"Projects: {len(self.state['projects'])}")
        lines.append(f"CSV Mappings: {len(self.state['csv_mappings'])}")
        lines.append(f"Upload History: {len(self.state['upload_history'])} records")
        lines.append("")

        if self.state["ontology_sync"]["last_sync"]:
            lines.append("Ontology Sync:")
            lines.append(f"  Last Sync: {self.state['ontology_sync']['last_sync']}")
            lines.append(f"  File: {self.state['ontology_sync']['ontology_file']}")
            lines.append(f"  Synced Datasets: {len(self.state['ontology_sync']['synced_datasets'])}")
        else:
            lines.append("Ontology Sync: Not synced")

        return "\n".join(lines)


# CLI for testing/debugging
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python foundry_state_manager.py <command>")
        print("\nCommands:")
        print("  summary    - Show state summary")
        print("  clear      - Clear all state")
        print("  export <file> - Export state to file")
        sys.exit(1)

    manager = FoundryStateManager()
    command = sys.argv[1]

    if command == "summary":
        print(manager.get_summary())
    elif command == "clear":
        manager.clear_state()
        print("✓ State cleared")
    elif command == "export" and len(sys.argv) > 2:
        manager.export_state(sys.argv[2])
        print(f"✓ State exported to {sys.argv[2]}")
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
