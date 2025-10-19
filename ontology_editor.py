#!/usr/bin/env python3
"""
Ontology Editor

Provides high-level interface for modifying existing Palantir ontology files.
"""

import uuid
from typing import Dict, List, Optional, Any


def generate_rid(service: str, type_name: str) -> str:
    """Generate a unique Palantir Resource ID"""
    return f"ri.{service}.main.{type_name}.{uuid.uuid4()}"


class OntologyEditorError(Exception):
    """Base exception for ontology editor errors"""
    pass


class DuplicateError(OntologyEditorError):
    """Raised when trying to add a duplicate entity"""
    pass


class NotFoundError(OntologyEditorError):
    """Raised when referenced entity not found"""
    pass


class OntologyEditor:
    """High-level editor for modifying existing ontologies"""

    def __init__(self, ontology_data: Dict):
        """
        Initialize editor with existing ontology data.

        Args:
            ontology_data: Parsed ontology JSON
        """
        self.data = ontology_data

        # Ensure required top-level keys exist
        if "objectTypes" not in self.data:
            self.data["objectTypes"] = []
        if "relations" not in self.data:
            self.data["relations"] = []
        if "actionTypes" not in self.data:
            self.data["actionTypes"] = []

        # Detect shortcode from existing object types
        self._shortcode = self._detect_shortcode()

    def to_dict(self) -> Dict:
        """Get the current ontology data"""
        return self.data

    def _detect_shortcode(self) -> Optional[str]:
        """
        Detect the ontology shortcode from existing object type IDs.

        Returns:
            Shortcode (e.g., 'r7hnpvar') or None if not found
        """
        for obj_type in self.data.get("objectTypes", []):
            obj_id = obj_type.get("id", "")
            # IDs are in format: {shortcode}.{name}
            if "." in obj_id:
                parts = obj_id.split(".")
                if len(parts) >= 2:
                    # Return the first part as shortcode
                    return parts[0]
        return None

    def get_shortcode(self) -> Optional[str]:
        """Get the detected ontology shortcode"""
        return self._shortcode

    def generate_object_id(self, name: str, use_shortcode: bool = True) -> str:
        """
        Generate an object ID, optionally using the ontology's shortcode.

        Args:
            name: Object name (will be converted to lowercase with dots/hyphens)
            use_shortcode: If True and shortcode exists, use it as prefix

        Returns:
            Generated object ID
        """
        if use_shortcode and self._shortcode:
            return f"{self._shortcode}.{name}"
        return name

    # ========== Object Type Operations ==========

    def add_object_type(
        self,
        api_name: str,
        object_id: Optional[str] = None,
        primary_key: str = None,
        display_name: Optional[str] = None,
        plural_name: Optional[str] = None,
        description: Optional[str] = None,
        icon_color: str = "#4C90F0",
        icon_locator: str = "cube",
        status: str = "experimental",
        backing_dataset_rid: Optional[str] = None,
        use_shortcode: bool = True
    ) -> str:
        """
        Add a new object type to the ontology.

        Args:
            api_name: PascalCase API name (e.g., "Part")
            object_id: Dotted lowercase ID (e.g., "mycompany.part"). If None, auto-generated from api_name
            primary_key: Property ID to use as primary key
            display_name: Human-readable name
            plural_name: Plural display name
            description: Description
            icon_color: Icon color (hex)
            icon_locator: Blueprint icon name
            status: Status type (experimental/editable/example)
            backing_dataset_rid: RID of the backing Foundry dataset (optional)
            use_shortcode: If True, auto-prefix object_id with detected shortcode

        Returns:
            RID of created object type

        Raises:
            DuplicateError: If object type with same API name or ID already exists
        """
        # Auto-generate object_id if not provided
        if object_id is None:
            # Convert PascalCase to kebab-case
            import re
            name = re.sub(r'(?<!^)(?=[A-Z])', '-', api_name).lower()
            object_id = self.generate_object_id(name, use_shortcode=use_shortcode)

        # Check for duplicates
        if self.get_object_type_by_api_name(api_name):
            raise DuplicateError(f"Object type with API name '{api_name}' already exists")

        for obj_type in self.data["objectTypes"]:
            if obj_type["id"] == object_id:
                raise DuplicateError(f"Object type with ID '{object_id}' already exists")

        # Generate RID
        rid = generate_rid("ontology", "object-type")

        # Build datasources array
        datasources = []
        if backing_dataset_rid:
            datasources.append({
                "version": "v1",
                "backingResourceRid": backing_dataset_rid,
                "datasourceRid": generate_rid("ontology", "datasource"),
                "redacted": False,
                "type": "dataset"
            })

        # Create object type
        obj_type = {
            "id": object_id,
            "rid": rid,
            "apiName": api_name,
            "status": {
                "type": status,
                status: {}
            },
            "redacted": None,
            "primaryKeys": [primary_key] if primary_key else [],
            "properties": [],
            "datasources": datasources,
            "propertyValuePointerDatasourceMapping": {
                "timeSeriesConfig": {}
            },
            "onlyAllowPrivilegedEdits": False,
            "titlePropertyId": primary_key,
            "displayMetadata": {
                "displayName": display_name or api_name,
                "pluralDisplayName": plural_name or (display_name or api_name) + "s",
                "description": description,
                "visibility": "NORMAL",
                "groupDisplayName": None,
                "icon": {
                    "type": "blueprint",
                    "blueprint": {
                        "color": icon_color,
                        "locator": icon_locator
                    }
                }
            },
            "traits": {},
            "entityConfig": {
                "objectDbTypeConfigs": {
                    "highbury": {
                        "objectDbConfigs": {
                            "ri.highbury.main.cluster.1": {
                                "configValue": "{}"
                            }
                        }
                    }
                }
            },
            "targetStorageBackend": {
                "type": "objectStorageV2",
                "objectStorageV2": {}
            },
            "typeGroups": []
        }

        self.data["objectTypes"].append(obj_type)
        return rid

    def get_object_type_by_api_name(self, api_name: str) -> Optional[Dict]:
        """Find object type by API name"""
        for obj_type in self.data["objectTypes"]:
            if obj_type["apiName"] == api_name:
                return obj_type
        return None

    def get_object_type_rid(self, api_name: str) -> Optional[str]:
        """Get RID for object type by API name"""
        obj_type = self.get_object_type_by_api_name(api_name)
        return obj_type["rid"] if obj_type else None

    def list_object_types(self) -> List[Dict[str, str]]:
        """List all object types with basic info"""
        return [
            {
                "apiName": obj["apiName"],
                "id": obj["id"],
                "rid": obj["rid"],
                "displayName": obj["displayMetadata"]["displayName"],
                "propertyCount": len(obj["properties"])
            }
            for obj in self.data["objectTypes"]
        ]

    # ========== Property Operations ==========

    def add_property(
        self,
        object_type_api_name: str,
        prop_id: str,
        base_type: str,
        api_name: Optional[str] = None,
        display_name: Optional[str] = None,
        description: Optional[str] = None,
        is_array: bool = False,
        searchable: bool = False,
        sortable: bool = False,
        status: str = "experimental",
        column_name: Optional[str] = None
    ) -> str:
        """
        Add a property to an existing object type.

        Args:
            object_type_api_name: API name of the object type
            prop_id: snake_case property ID
            base_type: Base type (STRING, INTEGER, LONG, DOUBLE, FLOAT, etc.)
            api_name: camelCase API name (auto-generated if not provided)
            display_name: Human-readable name
            description: Description
            is_array: Whether this is an array property
            searchable: Enable search indexing
            sortable: Enable sorting in UI
            status: Status type
            column_name: Dataset column name (for mapping to backing dataset). Defaults to prop_id if object type has backing dataset

        Returns:
            RID of created property

        Raises:
            NotFoundError: If object type not found
            DuplicateError: If property with same ID already exists on this object type
        """
        obj_type = self.get_object_type_by_api_name(object_type_api_name)
        if not obj_type:
            raise NotFoundError(f"Object type '{object_type_api_name}' not found")

        # Check for duplicate property ID
        for prop in obj_type["properties"]:
            if prop["id"] == prop_id:
                raise DuplicateError(
                    f"Property '{prop_id}' already exists on object type '{object_type_api_name}'"
                )

        # Auto-generate API name from prop_id if not provided
        if not api_name:
            api_name = self._to_camel_case(prop_id)

        # Generate RID
        rid = generate_rid("ontology", "property")

        # Build render hints
        render_hints = []
        if searchable:
            render_hints.append("SELECTABLE")
        if sortable:
            render_hints.append("SORTABLE")

        # Check if object type has a backing dataset
        source_mapping = None
        if obj_type.get("datasources"):
            # Object type has a backing dataset - create source mapping
            for datasource in obj_type["datasources"]:
                if datasource.get("type") == "dataset":
                    backing_rid = datasource.get("backingResourceRid")
                    if backing_rid:
                        # Use provided column_name or default to prop_id
                        col_name = column_name if column_name is not None else prop_id
                        source_mapping = {
                            "columnName": col_name,
                            "datasourceBackingResourceRid": backing_rid,
                            "type": "datasourceColumn"
                        }
                        break

        # Create property
        prop = {
            "rid": rid,
            "id": prop_id,
            "apiName": api_name,
            "sharedPropertyTypeApiName": None,
            "sharedPropertyTypeRid": None,
            "displayMetadata": {
                "displayName": display_name or prop_id.replace('_', ' ').title(),
                "description": description,
                "visibility": "NORMAL"
            },
            "baseType": {
                "type": base_type.upper()
            },
            "type": "array" if is_array else "singular",
            "indexedForSearch": searchable,
            "renderHints": render_hints,
            "typeClasses": [],
            "status": {
                "type": status,
                status: {}
            },
            "searchCapabilities": {
                "wildcardOptimized": searchable and base_type.upper() == "STRING",
                "fullTextRegex": False
            },
            "inlineAction": None,
            "ruleSetBinding": None,
            "baseFormatter": None,
            "source": source_mapping,
            "primaryKeyMapping": {}
        }

        obj_type["properties"].append(prop)
        return rid

    def _to_camel_case(self, snake_str: str) -> str:
        """Convert snake_case to camelCase"""
        components = snake_str.split('_')
        return components[0] + ''.join(x.title() for x in components[1:])

    # ========== Relationship Operations ==========

    def add_relationship(
        self,
        one_type_api_name: str,
        many_type_api_name: str,
        relation_id: str,
        one_to_many_link_name: Optional[str] = None,
        many_to_one_link_name: Optional[str] = None,
        one_to_many_display: Optional[str] = None,
        many_to_one_display: Optional[str] = None,
        status: str = "experimental"
    ) -> str:
        """
        Add a one-to-many relationship between two object types.

        Args:
            one_type_api_name: API name of the "one" side object type
            many_type_api_name: API name of the "many" side object type
            relation_id: ID for the relationship
            one_to_many_link_name: API name for one→many link (default: lowercase many type + 's')
            many_to_one_link_name: API name for many→one link (default: lowercase one type)
            one_to_many_display: Display name for one→many link
            many_to_one_display: Display name for many→one link
            status: Status type

        Returns:
            RID of created relationship

        Raises:
            NotFoundError: If either object type not found
            DuplicateError: If relationship with same ID already exists
        """
        # Verify both object types exist
        one_type = self.get_object_type_by_api_name(one_type_api_name)
        many_type = self.get_object_type_by_api_name(many_type_api_name)

        if not one_type:
            raise NotFoundError(f"Object type '{one_type_api_name}' not found")
        if not many_type:
            raise NotFoundError(f"Object type '{many_type_api_name}' not found")

        # Check for duplicate relation ID
        for rel in self.data["relations"]:
            if rel["id"] == relation_id:
                raise DuplicateError(f"Relationship '{relation_id}' already exists")

        # Auto-generate link names if not provided
        if not one_to_many_link_name:
            one_to_many_link_name = many_type_api_name[0].lower() + many_type_api_name[1:] + "s"
        if not many_to_one_link_name:
            many_to_one_link_name = one_type_api_name[0].lower() + one_type_api_name[1:]

        # Generate RID
        rid = generate_rid("ontology", "relation")

        # Create relationship
        relation = {
            "id": relation_id,
            "rid": rid,
            "status": {
                "type": status,
                status: {}
            },
            "description": None,
            "redacted": None,
            "definition": {
                "type": "oneToMany",
                "oneToMany": {
                    "oneToManyLinkMetadata": {
                        "apiName": one_to_many_link_name,
                        "displayMetadata": {
                            "displayName": one_to_many_display or one_to_many_link_name,
                            "visibility": "NORMAL"
                        },
                        "typeClasses": []
                    },
                    "manyToOneLinkMetadata": {
                        "apiName": many_to_one_link_name,
                        "displayMetadata": {
                            "displayName": many_to_one_display or many_to_one_link_name,
                            "visibility": "NORMAL"
                        },
                        "typeClasses": []
                    },
                    "oneType": one_type["rid"],
                    "manyType": many_type["rid"]
                }
            },
            "entityConfig": {
                "objectDbTypeConfigs": {
                    "highbury": {
                        "objectDbConfigs": {
                            "ri.highbury.main.cluster.1": {
                                "configValue": "{}"
                            }
                        }
                    }
                }
            },
            "targetStorageBackend": {
                "type": "objectStorageV2",
                "objectStorageV2": {}
            },
            "typeGroups": []
        }

        self.data["relations"].append(relation)
        return rid

    def list_relationships(self) -> List[Dict[str, str]]:
        """List all relationships with basic info"""
        result = []
        for rel in self.data["relations"]:
            if rel["definition"]["type"] == "oneToMany":
                one_to_many = rel["definition"]["oneToMany"]
                one_rid = one_to_many.get("oneType", "")
                many_rid = one_to_many.get("manyType", "")

                # Find object type names from RIDs
                one_name = self._get_object_type_name_by_rid(one_rid)
                many_name = self._get_object_type_name_by_rid(many_rid)

                result.append({
                    "id": rel["id"],
                    "rid": rel["rid"],
                    "oneType": one_name or one_rid,
                    "manyType": many_name or many_rid,
                    "oneToManyLink": one_to_many["oneToManyLinkMetadata"]["apiName"],
                    "manyToOneLink": one_to_many["manyToOneLinkMetadata"]["apiName"]
                })

        return result

    def _get_object_type_name_by_rid(self, rid: str) -> Optional[str]:
        """Get object type API name by RID"""
        for obj in self.data["objectTypes"]:
            if obj["rid"] == rid:
                return obj["apiName"]
        return None

    # ========== Action Type Operations ==========

    def add_action_type(
        self,
        api_name: str,
        display_name: Optional[str] = None,
        description: Optional[str] = None,
        status: str = "experimental"
    ) -> str:
        """
        Add a basic action type (without parameters or logic).

        Args:
            api_name: camelCase API name
            display_name: Human-readable name
            description: Description
            status: Status type

        Returns:
            RID of created action type

        Raises:
            DuplicateError: If action type with same API name exists
        """
        # Check for duplicates
        for action in self.data["actionTypes"]:
            metadata = action.get("metadata", {})
            if metadata.get("apiName") == api_name:
                raise DuplicateError(f"Action type '{api_name}' already exists")

        # Generate RID
        rid = generate_rid("actions", "action-type")

        # Create action type (format: RID in metadata only, as per real exports)
        action = {
            "metadata": {
                "rid": rid,
                "apiName": api_name,
                "displayMetadata": {
                    "displayName": display_name or api_name,
                    "description": description,
                    "visibility": "NORMAL"
                },
                "status": {
                    "type": status,
                    status: {}
                }
            },
            "actionTypeLogic": {
                "validation": {}
            }
        }

        self.data["actionTypes"].append(action)
        return rid

    def list_action_types(self) -> List[Dict[str, str]]:
        """List all action types with basic info"""
        return [
            {
                "apiName": action["metadata"]["apiName"],
                "rid": action["metadata"]["rid"],
                "displayName": action["metadata"]["displayMetadata"]["displayName"]
            }
            for action in self.data["actionTypes"]
        ]
