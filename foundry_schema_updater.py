#!/usr/bin/env python3
"""
Script to update dataset schema including column names and descriptions using Palantir Foundry SDK.
This script can modify column metadata such as descriptions while maintaining the data structure.
"""

from typing import Dict, List, Optional, Any


class DatasetSchemaUpdater:
    """
    Updates Foundry dataset schemas with descriptions and metadata.

    Integrates with foundry_sdk to apply schema changes.
    """

    def __init__(self, client):
        """
        Initialize with Foundry SDK client.

        Args:
            client: FoundryClient instance (from foundry_sdk)
        """
        self.client = client

    def get_current_schema(self, dataset_rid: str, branch_name: str = "master") -> Dict:
        """
        Retrieve the current schema of a dataset.

        Args:
            dataset_rid: The RID of the dataset
            branch_name: The branch name (default: 'master')

        Returns:
            The current schema as a dictionary
        """
        print(f"Fetching current schema for dataset: {dataset_rid}")

        try:
            # Try foundry_sdk API
            try:
                from foundry_sdk import PalantirRPCException

                schema_response = self.client.datasets.Dataset.get_schema(
                    dataset_rid,
                    branch_name=branch_name
                )

                # Extract schema from response
                if hasattr(schema_response, 'schema'):
                    schema = schema_response.schema
                else:
                    schema = schema_response

            except ImportError:
                # Fallback: try alternative SDK method
                schema_response = self.client.get_dataset_schema(dataset_rid)
                schema = schema_response.get('schema', schema_response)

            print("Current schema retrieved successfully")
            return schema

        except Exception as e:
            print(f"Error fetching schema: {e}")
            raise

    def update_schema_with_descriptions(
        self,
        dataset_rid: str,
        column_updates: Dict[str, Dict[str, Any]],
        branch_name: str = "master"
    ):
        """
        Update dataset schema with new column descriptions and metadata.

        Args:
            dataset_rid: The RID of the dataset
            column_updates: Dictionary mapping column names to their updates
                           Format: {
                               'column_name': {
                                   'description': 'New description',
                                   'new_name': 'optional_new_column_name',  # Optional
                                   'custom_metadata': {'key': 'value'}      # Optional
                               }
                           }
            branch_name: The branch name (default: 'master')
        """
        print(f"\n{'='*80}")
        print(f"Updating schema for dataset: {dataset_rid}")
        print(f"{'='*80}\n")

        # Get current schema
        current_schema = self.get_current_schema(dataset_rid, branch_name)

        # Build updated schema
        updated_schema = self._build_updated_schema(current_schema, column_updates)

        # Apply the schema update
        try:
            print("\nApplying schema updates...")

            # Try foundry_sdk API
            try:
                from foundry_sdk import PalantirRPCException

                response = self.client.datasets.Dataset.put_schema(
                    dataset_rid,
                    schema=updated_schema,
                    branch_name=branch_name
                )
            except ImportError:
                # Fallback: use alternative method
                print("Warning: Using fallback schema update method")
                response = self._update_schema_fallback(dataset_rid, updated_schema, branch_name)

            print("✓ Schema updated successfully!")
            return response

        except Exception as e:
            print(f"Error updating schema: {e}")
            raise

    def _build_updated_schema(
        self,
        current_schema: Dict,
        column_updates: Dict[str, Dict[str, Any]]
    ) -> Dict:
        """
        Build an updated schema by applying column updates to the current schema.

        Args:
            current_schema: The current dataset schema
            column_updates: Dictionary of column updates

        Returns:
            Updated schema dictionary
        """
        # Handle both fieldSchemaList and field_schema_list
        field_list_key = None
        if isinstance(current_schema, dict):
            if 'fieldSchemaList' in current_schema:
                field_list_key = 'fieldSchemaList'
            elif 'field_schema_list' in current_schema:
                field_list_key = 'field_schema_list'

        if field_list_key:
            fields = current_schema[field_list_key]
        elif hasattr(current_schema, 'field_schema_list'):
            fields = current_schema.field_schema_list
        elif hasattr(current_schema, 'fieldSchemaList'):
            fields = current_schema.fieldSchemaList
        else:
            raise ValueError("Could not find field schema list in current schema")

        # Update fields
        updated_fields = []

        for field in fields:
            field_dict = field if isinstance(field, dict) else self._serialize_field(field)
            field_name = field_dict.get('name')

            if field_name in column_updates:
                updates = column_updates[field_name]
                print(f"  Updating column: {field_name}")

                # Update column name if specified
                if 'new_name' in updates:
                    new_name = updates['new_name']
                    print(f"    - Renaming to: {new_name}")
                    field_dict['name'] = new_name

                # Update or create custom metadata
                custom_metadata = field_dict.get('customMetadata', {})
                if custom_metadata is None:
                    custom_metadata = {}

                # Update description
                if 'description' in updates:
                    description = updates['description']
                    print(f"    - Setting description: {description}")
                    custom_metadata['description'] = description

                # Add any other custom metadata
                if 'custom_metadata' in updates:
                    for key, value in updates['custom_metadata'].items():
                        print(f"    - Setting custom metadata '{key}': {value}")
                        custom_metadata[key] = value

                field_dict['customMetadata'] = custom_metadata

            updated_fields.append(field_dict)

        # Build the updated schema
        updated_schema = {
            'fieldSchemaList': updated_fields
        }

        return updated_schema

    def _serialize_field(self, field: Any) -> Dict:
        """Convert a field object to a dictionary."""
        if isinstance(field, dict):
            return field

        result = {}
        for attr in ['name', 'type', 'nullable', 'customMetadata', 'custom_metadata',
                     'arraySubtype', 'array_subtype', 'precision', 'scale',
                     'mapKeyType', 'map_key_type', 'mapValueType', 'map_value_type',
                     'subSchemas', 'sub_schemas', 'userDefinedTypeClass',
                     'user_defined_type_class']:
            if hasattr(field, attr):
                value = getattr(field, attr)
                if value is not None:
                    # Convert snake_case to camelCase for API
                    if '_' in attr:
                        attr = self._to_camel_case(attr)
                    result[attr] = value

        return result

    def _to_camel_case(self, snake_str: str) -> str:
        """Convert snake_case to camelCase."""
        components = snake_str.split('_')
        return components[0] + ''.join(x.title() for x in components[1:])

    def _update_schema_fallback(self, dataset_rid: str, schema: Dict, branch_name: str):
        """Fallback method for updating schema"""
        # This would use an alternative API method if foundry_sdk isn't available
        # For now, just return a placeholder
        print("Warning: Fallback schema update not fully implemented")
        return {"status": "pending_implementation"}

    def print_schema_summary(self, dataset_rid: str, branch_name: str = "master"):
        """Print a summary of the current dataset schema."""
        schema = self.get_current_schema(dataset_rid, branch_name)

        print(f"\n{'='*80}")
        print(f"Schema Summary for {dataset_rid}")
        print(f"{'='*80}\n")

        # Get field list
        if isinstance(schema, dict) and 'fieldSchemaList' in schema:
            fields = schema['fieldSchemaList']
        elif isinstance(schema, dict) and 'field_schema_list' in schema:
            fields = schema['field_schema_list']
        elif hasattr(schema, 'field_schema_list'):
            fields = schema.field_schema_list
        else:
            print("Could not extract fields from schema")
            return

        print(f"Total columns: {len(fields)}\n")

        for i, field in enumerate(fields, 1):
            field_dict = field if isinstance(field, dict) else self._serialize_field(field)

            name = field_dict.get('name', 'Unknown')
            field_type = field_dict.get('type', 'Unknown')
            nullable = field_dict.get('nullable', True)

            custom_metadata = field_dict.get('customMetadata') or field_dict.get('custom_metadata', {})
            description = custom_metadata.get('description', 'No description') if custom_metadata else 'No description'

            print(f"{i}. {name}")
            print(f"   Type: {field_type}")
            print(f"   Nullable: {nullable}")
            print(f"   Description: {description}")
            print()


def main():
    """Example usage"""
    # This requires foundry_sdk to be installed
    try:
        from foundry_sdk import FoundryClient, UserTokenAuth
    except ImportError:
        print("Error: foundry_sdk not installed. Install with: pip install foundry-platform-sdk")
        return

    # Initialize the Foundry client
    client = FoundryClient(
        auth=UserTokenAuth("YOUR_TOKEN_HERE"),
        hostname="your-instance.palantirfoundry.com"
    )

    # Create schema updater
    updater = DatasetSchemaUpdater(client)

    # Dataset to update
    dataset_rid = "ri.foundry.main.dataset.YOUR_DATASET_RID"
    branch_name = "master"

    # Print current schema
    print("BEFORE UPDATE:")
    updater.print_schema_summary(dataset_rid, branch_name)

    # Define column updates
    column_updates = {
        'user_id': {
            'description': 'Unique identifier for each user in the system',
            'custom_metadata': {
                'pii': 'true',
                'data_category': 'identifier'
            }
        },
        'email': {
            'description': 'User email address for communication',
            'custom_metadata': {
                'pii': 'true',
                'data_category': 'contact_info'
            }
        },
        'created_date': {
            'description': 'Timestamp when the user account was created',
            'custom_metadata': {
                'data_category': 'temporal'
            }
        },
        # Example of renaming a column
        'old_column_name': {
            'new_name': 'new_column_name',
            'description': 'This column has been renamed and described'
        }
    }

    # Update the schema
    updater.update_schema_with_descriptions(
        dataset_rid,
        column_updates,
        branch_name
    )

    # Print updated schema
    print("\n" + "="*80)
    print("AFTER UPDATE:")
    updater.print_schema_summary(dataset_rid, branch_name)


if __name__ == "__main__":
    main()
