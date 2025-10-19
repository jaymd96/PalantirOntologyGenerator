#!/usr/bin/env python3
"""
Foundry Uploader
Wrapper for Palantir Foundry Platform SDK operations.

Handles:
- Creating datasets, folders, and projects
- Uploading CSV data to datasets
- Transaction management
- Schema application
- Integration with FoundryStateManager
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Any
from foundry_platform_sdk import FoundryClient
from foundry_state_manager import FoundryStateManager


class FoundryUploader:
    """Manages Foundry upload operations using Platform SDK."""

    def __init__(self, client: FoundryClient, state_manager: Optional[FoundryStateManager] = None):
        """Initialize uploader.

        Args:
            client: Foundry Platform SDK client
            state_manager: State manager for RID persistence
        """
        self.client = client
        self.state_manager = state_manager or FoundryStateManager()

    # Folder operations

    def create_folder(self, name: str, parent_folder_rid: Optional[str] = None) -> str:
        """Create a folder in Foundry.

        Args:
            name: Folder name
            parent_folder_rid: Parent folder RID (optional)

        Returns:
            Folder RID
        """
        # Check if already exists in state
        existing_rid = self.state_manager.get_folder_rid(name)
        if existing_rid:
            print(f"ℹ️  Folder '{name}' already exists (RID: {existing_rid})")
            return existing_rid

        print(f"📁 Creating folder: {name}...")

        try:
            response = self.client.filesystem.Folder.create(
                name=name,
                parent_folder_rid=parent_folder_rid
            )

            folder_rid = response.rid
            self.state_manager.add_folder(name, folder_rid, parent_folder_rid)

            print(f"✓ Folder created: {name} (RID: {folder_rid})")
            return folder_rid

        except Exception as e:
            print(f"✗ Failed to create folder '{name}': {e}")
            raise

    # Project operations

    def create_project(self, name: str) -> str:
        """Create a project in Foundry.

        Args:
            name: Project name

        Returns:
            Project RID
        """
        # Check if already exists in state
        existing_rid = self.state_manager.get_project_rid(name)
        if existing_rid:
            print(f"ℹ️  Project '{name}' already exists (RID: {existing_rid})")
            return existing_rid

        print(f"📂 Creating project: {name}...")

        try:
            response = self.client.filesystem.Project.create(name=name)

            project_rid = response.rid
            self.state_manager.add_project(name, project_rid)

            print(f"✓ Project created: {name} (RID: {project_rid})")
            return project_rid

        except Exception as e:
            print(f"✗ Failed to create project '{name}': {e}")
            raise

    # Dataset operations

    def create_dataset(self, name: str, parent_folder_rid: str,
                      schema: Optional[Dict] = None) -> str:
        """Create a dataset in Foundry.

        Args:
            name: Dataset name
            parent_folder_rid: Parent folder RID
            schema: Optional dataset schema

        Returns:
            Dataset RID
        """
        # Check if already exists in state
        existing_rid = self.state_manager.get_dataset_rid(name)
        if existing_rid:
            print(f"ℹ️  Dataset '{name}' already exists (RID: {existing_rid})")
            return existing_rid

        print(f"📊 Creating dataset: {name}...")

        try:
            response = self.client.datasets.Dataset.create(
                name=name,
                parent_folder_rid=parent_folder_rid
            )

            dataset_rid = response.rid
            self.state_manager.add_dataset(
                name=name,
                rid=dataset_rid,
                schema=schema,
                parent_folder_rid=parent_folder_rid
            )

            print(f"✓ Dataset created: {name} (RID: {dataset_rid})")

            # Apply schema if provided
            if schema:
                self._apply_schema(dataset_rid, schema)

            return dataset_rid

        except Exception as e:
            print(f"✗ Failed to create dataset '{name}': {e}")
            raise

    def _apply_schema(self, dataset_rid: str, schema: Dict):
        """Apply schema to a dataset.

        Args:
            dataset_rid: Dataset RID
            schema: Schema definition
        """
        # Note: Schema application depends on the specific Foundry SDK version
        # This is a placeholder for actual schema API calls
        print(f"  Applying schema to dataset {dataset_rid}...")
        # TODO: Implement actual schema application via SDK
        # The SDK may have methods like:
        # self.client.datasets.Dataset.update_schema(dataset_rid, schema)

    # Upload operations

    def upload_csv(self, csv_file: str, dataset_name: str,
                  dataset_rid: Optional[str] = None,
                  parent_folder_rid: Optional[str] = None,
                  branch: str = "master") -> Dict[str, Any]:
        """Upload CSV file to Foundry dataset.

        Args:
            csv_file: Path to CSV file
            dataset_name: Dataset name
            dataset_rid: Dataset RID (creates if not provided)
            parent_folder_rid: Parent folder RID (required if creating dataset)
            branch: Branch name (default: master)

        Returns:
            Upload result dict with dataset_rid, row_count, etc.
        """
        csv_path = Path(csv_file)

        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_file}")

        # Check if already uploaded
        if self.state_manager.is_csv_uploaded(str(csv_file)):
            mapping = self.state_manager.get_csv_mapping(str(csv_file))
            print(f"⚠️  CSV '{csv_file}' already uploaded to {mapping['dataset_name']}")
            print(f"   Use --force to re-upload")
            return mapping

        print(f"⬆️  Uploading CSV: {csv_path.name} → {dataset_name}...")

        try:
            # Create dataset if RID not provided
            if not dataset_rid:
                if not parent_folder_rid:
                    raise ValueError("parent_folder_rid required when creating new dataset")
                dataset_rid = self.create_dataset(dataset_name, parent_folder_rid)

            # Read CSV to get row count
            df = pd.read_csv(csv_file)
            row_count = len(df)

            print(f"  Rows: {row_count:,}")
            print(f"  Columns: {len(df.columns)}")

            # Read file as binary
            with open(csv_file, 'rb') as f:
                file_content = f.read()

            # Upload file (creates transaction automatically)
            print(f"  Uploading to Foundry...")
            self.client.datasets.Dataset.File.upload(
                dataset_rid=dataset_rid,
                file_path=csv_path.name,
                body=file_content,
                branch=branch
            )

            # Record in state
            self.state_manager.add_upload_record(
                csv_file=str(csv_file),
                dataset_name=dataset_name,
                dataset_rid=dataset_rid,
                row_count=row_count,
                status="success"
            )

            # Update dataset info
            self.state_manager.add_dataset(
                name=dataset_name,
                rid=dataset_rid,
                csv_file=str(csv_file),
                parent_folder_rid=parent_folder_rid
            )

            print(f"✓ Upload complete: {csv_path.name}")

            return {
                "dataset_name": dataset_name,
                "dataset_rid": dataset_rid,
                "csv_file": str(csv_file),
                "row_count": row_count,
                "status": "success"
            }

        except Exception as e:
            print(f"✗ Upload failed: {e}")

            # Record failure in state
            self.state_manager.add_upload_record(
                csv_file=str(csv_file),
                dataset_name=dataset_name,
                dataset_rid=dataset_rid or "unknown",
                row_count=0,
                status="failed",
                error=str(e)
            )

            raise

    def upload_csv_with_transaction(self, csv_file: str, dataset_rid: str,
                                    branch: str = "master") -> Dict[str, Any]:
        """Upload CSV with manual transaction control.

        Useful for uploading multiple files to same dataset.

        Args:
            csv_file: Path to CSV file
            dataset_rid: Dataset RID
            branch: Branch name (default: master)

        Returns:
            Transaction info dict
        """
        csv_path = Path(csv_file)

        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_file}")

        print(f"⬆️  Creating transaction for {dataset_rid}...")

        try:
            # Create transaction
            transaction = self.client.datasets.Dataset.Transaction.create(
                dataset_rid=dataset_rid,
                create_transaction_request={},
                branch=branch
            )

            transaction_rid = transaction.rid
            print(f"  Transaction created: {transaction_rid}")

            # Upload file
            print(f"  Uploading {csv_path.name}...")
            with open(csv_file, 'rb') as f:
                self.client.datasets.Dataset.File.upload(
                    body=f.read(),
                    dataset_rid=dataset_rid,
                    file_path=csv_path.name,
                    transaction_rid=transaction_rid,
                    branch=branch
                )

            # Commit transaction
            print(f"  Committing transaction...")
            self.client.datasets.Dataset.Transaction.commit(
                dataset_rid=dataset_rid,
                transaction_rid=transaction_rid,
                branch=branch
            )

            print(f"✓ Transaction committed: {csv_path.name}")

            return {
                "dataset_rid": dataset_rid,
                "transaction_rid": transaction_rid,
                "csv_file": str(csv_file),
                "status": "success"
            }

        except Exception as e:
            print(f"✗ Transaction failed: {e}")
            # Note: Transaction will auto-abort on failure
            raise

    # Batch operations

    def batch_upload_csvs(self, csv_files: List[str], parent_folder_rid: str,
                         create_folders: bool = True) -> Dict[str, Any]:
        """Upload multiple CSV files, creating datasets as needed.

        Args:
            csv_files: List of CSV file paths
            parent_folder_rid: Parent folder for datasets
            create_folders: Whether to organize datasets in folders

        Returns:
            Dict with upload results
        """
        results = {
            "successful": [],
            "failed": [],
            "total": len(csv_files)
        }

        print(f"📦 Batch upload: {len(csv_files)} CSV files")
        print("=" * 60)

        for i, csv_file in enumerate(csv_files, 1):
            csv_path = Path(csv_file)
            dataset_name = csv_path.stem

            print(f"\n[{i}/{len(csv_files)}] {dataset_name}")

            try:
                result = self.upload_csv(
                    csv_file=csv_file,
                    dataset_name=dataset_name,
                    parent_folder_rid=parent_folder_rid
                )
                results["successful"].append(result)

            except Exception as e:
                results["failed"].append({
                    "csv_file": csv_file,
                    "dataset_name": dataset_name,
                    "error": str(e)
                })

        print("\n" + "=" * 60)
        print(f"✓ Batch upload complete:")
        print(f"  Successful: {len(results['successful'])}")
        print(f"  Failed: {len(results['failed'])}")

        return results

    # Search and navigation operations

    def get_resource_by_path(self, path: str) -> Dict[str, Any]:
        """Get a resource (folder, project, dataset) by its path.

        Args:
            path: Resource path (e.g., "/My Org/My Project/My Dataset")
                 Leading slash is optional

        Returns:
            Resource info dict with RID, name, type, etc.
        """
        print(f"🔍 Finding resource: {path}")

        try:
            resource = self.client.filesystem.Resource.get_by_path(path=path)

            resource_info = {
                "rid": resource.rid,
                "path": resource.path,
                "display_name": resource.display_name,
                "type": resource.type,  # "folder", "project", "dataset", etc.
            }

            print(f"✓ Found: {resource.display_name} ({resource.type})")
            print(f"  RID: {resource.rid}")

            return resource_info

        except Exception as e:
            print(f"✗ Resource not found: {path}")
            print(f"  Error: {e}")
            raise

    def list_folder_children(self, folder_rid: str, page_size: int = 100) -> List[Dict[str, Any]]:
        """List all resources in a folder.

        Args:
            folder_rid: Folder RID
            page_size: Number of results per page (default: 100)

        Returns:
            List of resource info dicts
        """
        print(f"📂 Listing folder contents: {folder_rid}")

        children = []

        try:
            for resource in self.client.filesystem.Folder.children(
                folder_rid=folder_rid,
                page_size=page_size
            ):
                child_info = {
                    "rid": resource.rid,
                    "display_name": resource.display_name,
                    "type": resource.type,
                    "path": getattr(resource, "path", None)
                }
                children.append(child_info)

            print(f"✓ Found {len(children)} items")

            # Group by type
            by_type = {}
            for child in children:
                child_type = child["type"]
                by_type[child_type] = by_type.get(child_type, 0) + 1

            for child_type, count in by_type.items():
                print(f"  {child_type}: {count}")

            return children

        except Exception as e:
            print(f"✗ Failed to list folder: {e}")
            raise

    def find_datasets_in_folder(self, folder_rid: str, recursive: bool = False) -> List[Dict[str, Any]]:
        """Find all datasets in a folder.

        Args:
            folder_rid: Folder RID
            recursive: Whether to search recursively in subfolders

        Returns:
            List of dataset info dicts
        """
        datasets = []

        children = self.list_folder_children(folder_rid)

        for child in children:
            if child["type"] == "dataset":
                datasets.append(child)
            elif recursive and child["type"] == "folder":
                # Recursively search subfolders
                sub_datasets = self.find_datasets_in_folder(child["rid"], recursive=True)
                datasets.extend(sub_datasets)

        return datasets

    def search_folder_by_name(self, folder_name: str, parent_path: str = "/") -> Optional[str]:
        """Search for a folder by name within a parent path.

        Args:
            folder_name: Folder name to search for
            parent_path: Parent path to search within

        Returns:
            Folder RID if found, None otherwise
        """
        try:
            # Try direct path match first
            full_path = f"{parent_path.rstrip('/')}/{folder_name}"
            resource = self.get_resource_by_path(full_path)

            if resource["type"] == "folder":
                return resource["rid"]

        except:
            pass

        return None

    def get_folder_info(self, folder_rid: str) -> Dict[str, Any]:
        """Get information about a folder.

        Args:
            folder_rid: Folder RID

        Returns:
            Folder info dict
        """
        try:
            folder = self.client.filesystem.Folder.get(folder_rid=folder_rid)

            return {
                "rid": folder.rid,
                "display_name": getattr(folder, "display_name", None),
                "type": "folder"
            }

        except Exception as e:
            print(f"✗ Failed to get folder info: {e}")
            raise

    def get_project_info(self, project_rid: str) -> Dict[str, Any]:
        """Get information about a project.

        Args:
            project_rid: Project RID

        Returns:
            Project info dict
        """
        try:
            project = self.client.filesystem.Project.get(project_rid=project_rid)

            return {
                "rid": project.rid,
                "display_name": getattr(project, "display_name", None),
                "type": "project"
            }

        except Exception as e:
            print(f"✗ Failed to get project info: {e}")
            raise

    def list_spaces(self) -> List[Dict[str, Any]]:
        """List all top-level spaces.

        Returns:
            List of space info dicts
        """
        print("🏢 Listing spaces...")

        try:
            spaces = []
            for space in self.client.filesystem.Space.list():
                space_info = {
                    "rid": space.rid,
                    "display_name": getattr(space, "display_name", space.rid),
                    "type": "space"
                }
                spaces.append(space_info)
                print(f"  {space_info['display_name']}")

            return spaces

        except Exception as e:
            print(f"✗ Failed to list spaces: {e}")
            raise

    # Helper methods

    def get_or_create_folder(self, name: str, parent_folder_rid: Optional[str] = None) -> str:
        """Get existing folder RID or create new folder.

        Args:
            name: Folder name
            parent_folder_rid: Parent folder RID

        Returns:
            Folder RID
        """
        existing_rid = self.state_manager.get_folder_rid(name)
        if existing_rid:
            return existing_rid
        return self.create_folder(name, parent_folder_rid)

    def get_or_create_dataset(self, name: str, parent_folder_rid: str) -> str:
        """Get existing dataset RID or create new dataset.

        Args:
            name: Dataset name
            parent_folder_rid: Parent folder RID

        Returns:
            Dataset RID
        """
        existing_rid = self.state_manager.get_dataset_rid(name)
        if existing_rid:
            return existing_rid
        return self.create_dataset(name, parent_folder_rid)


# CLI for testing
if __name__ == "__main__":
    import sys
    import os

    print("Foundry Uploader")
    print("=" * 60)
    print("\nThis module requires:")
    print("1. Foundry SDK authentication (foundry-cli configure)")
    print("2. Valid FOUNDRY_TOKEN environment variable")
    print("\nUsage:")
    print("  from foundry_uploader import FoundryUploader")
    print("  from foundry_platform_sdk import FoundryClient")
    print("")
    print("  client = FoundryClient(...)")
    print("  uploader = FoundryUploader(client)")
    print("  uploader.upload_csv('data.csv', 'MyDataset', parent_folder_rid='...')")
    print("\nFor interactive use, run: foundry_agent.py")
