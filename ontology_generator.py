#!/usr/bin/env python3
"""
Palantir Ontology Generator

Programmatically build valid Palantir Foundry ontology JSON files.

Usage:
    builder = OntologyBuilder("My Supply Chain")

    # Add object type
    part = builder.add_object_type("Part", "mycompany.parts", primary_key="part_id")
    part.add_string_property("part_id", "Part ID", required=True, searchable=True)
    part.add_string_property("part_name", "Part Name", searchable=True)
    part.add_double_property("unit_cost", "Unit Cost", sortable=True)

    # Export
    builder.export("my_ontology.json")
"""

import json
import uuid
from typing import List, Dict, Optional, Any
from pathlib import Path


def generate_rid(service: str, type_name: str) -> str:
    """Generate a unique Palantir Resource ID"""
    return f"ri.{service}.main.{type_name}.{uuid.uuid4()}"


class PropertyBuilder:
    """Builder for object type properties"""

    def __init__(self, prop_id: str, api_name: str, display_name: str):
        self.rid = generate_rid("ontology", "property")
        self.prop_id = prop_id
        self.api_name = api_name or self._to_camel_case(prop_id)
        self.display_name = display_name
        self.description = None
        self.base_type = {"type": "STRING"}
        self.prop_type = "singular"
        self.indexed_for_search = False
        self.render_hints = []
        self.formatter = None

    def _to_camel_case(self, snake_str: str) -> str:
        """Convert snake_case to camelCase"""
        components = snake_str.split('_')
        return components[0] + ''.join(x.title() for x in components[1:])

    def set_description(self, desc: str):
        """Set property description"""
        self.description = desc
        return self

    def set_type(self, base_type: str):
        """
        Set base type: STRING, INTEGER, DOUBLE, BOOLEAN, TIMESTAMP, GEOPOINT
        """
        self.base_type = {"type": base_type.upper()}
        return self

    def set_array(self):
        """Make this property an array"""
        self.prop_type = "array"
        return self

    def set_searchable(self, searchable: bool = True):
        """Enable search indexing"""
        self.indexed_for_search = searchable
        return self

    def set_selectable(self):
        """Make filterable in UI"""
        if "SELECTABLE" not in self.render_hints:
            self.render_hints.append("SELECTABLE")
        return self

    def set_sortable(self):
        """Make sortable in UI"""
        if "SORTABLE" not in self.render_hints:
            self.render_hints.append("SORTABLE")
        return self

    def set_number_formatter(self, decimal_places: int = 2, use_grouping: bool = True):
        """Add number formatting"""
        self.formatter = {
            "type": "number",
            "number": {
                "base": {
                    "useGrouping": use_grouping,
                    "minimumFractionDigits": decimal_places,
                    "maximumFractionDigits": decimal_places
                }
            }
        }
        return self

    def set_date_formatter(self, format_str: str = "MM/dd/yyyy"):
        """Add date formatting"""
        self.formatter = {
            "type": "timestamp",
            "timestamp": {
                "format": {
                    "type": "stringFormat",
                    "stringFormat": format_str
                },
                "displayTimezone": {
                    "type": "user",
                    "user": {}
                }
            }
        }
        return self

    def build(self) -> Dict:
        """Build the property JSON"""
        prop = {
            "rid": self.rid,
            "id": self.prop_id,
            "apiName": self.api_name,
            "sharedPropertyTypeApiName": None,
            "sharedPropertyTypeRid": None,
            "displayMetadata": {
                "displayName": self.display_name,
                "description": self.description,
                "visibility": "NORMAL"
            },
            "baseType": self.base_type,
            "type": self.prop_type,
            "indexedForSearch": self.indexed_for_search,
            "renderHints": self.render_hints,
            "typeClasses": [],
            "status": {
                "type": "experimental",
                "experimental": {}
            },
            "searchCapabilities": {
                "wildcardOptimized": self.indexed_for_search,
                "fullTextRegex": False
            },
            "inlineAction": None,
            "ruleSetBinding": None,
            "baseFormatter": self.formatter,
            "source": None,
            "primaryKeyMapping": {}
        }
        return prop


class ObjectTypeBuilder:
    """Builder for object types"""

    def __init__(self, api_name: str, object_id: str, primary_key: str, type_group_rid: Optional[str] = None):
        self.rid = generate_rid("ontology", "object-type")
        self.api_name = api_name
        self.object_id = object_id
        self.primary_keys = [primary_key] if isinstance(primary_key, str) else primary_key
        self.properties = []
        self.display_name = api_name
        self.plural_name = api_name + "s"
        self.description = None
        self.icon_color = "#4C90F0"
        self.icon_locator = "cube"
        self.type_group_rids = [type_group_rid] if type_group_rid else []

    def set_display(self, display_name: str, plural_name: str, description: str = None):
        """Set display metadata"""
        self.display_name = display_name
        self.plural_name = plural_name
        self.description = description
        return self

    def set_icon(self, color: str, locator: str):
        """
        Set icon. Common locators: cube, person, document, tag, timeline, shop, truck
        """
        self.icon_color = color
        self.icon_locator = locator
        return self

    def add_property(self, builder: PropertyBuilder):
        """Add a property using PropertyBuilder"""
        self.properties.append(builder.build())
        return self

    def add_string_property(self, prop_id: str, display_name: str,
                           description: str = None, required: bool = False,
                           searchable: bool = False, sortable: bool = False):
        """Quick add string property"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("STRING")
        if description:
            prop.set_description(description)
        if searchable:
            prop.set_searchable().set_selectable()
        if sortable:
            prop.set_sortable()
        self.properties.append(prop.build())
        return self

    def add_integer_property(self, prop_id: str, display_name: str,
                            description: str = None, sortable: bool = False):
        """Quick add integer property"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("INTEGER")
        if description:
            prop.set_description(description)
        if sortable:
            prop.set_sortable()
        self.properties.append(prop.build())
        return self

    def add_double_property(self, prop_id: str, display_name: str,
                           description: str = None, sortable: bool = False,
                           decimal_places: int = 2):
        """Quick add double/float property"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("DOUBLE")
        prop.set_number_formatter(decimal_places)
        if description:
            prop.set_description(description)
        if sortable:
            prop.set_sortable()
        self.properties.append(prop.build())
        return self

    def add_boolean_property(self, prop_id: str, display_name: str, description: str = None):
        """Quick add boolean property"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("BOOLEAN")
        if description:
            prop.set_description(description)
        self.properties.append(prop.build())
        return self

    def add_timestamp_property(self, prop_id: str, display_name: str,
                              description: str = None, sortable: bool = False,
                              format_str: str = "MM/dd/yyyy"):
        """Quick add timestamp/date property"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("TIMESTAMP")
        prop.set_date_formatter(format_str)
        if description:
            prop.set_description(description)
        if sortable:
            prop.set_sortable()
        self.properties.append(prop.build())
        return self

    def add_array_property(self, prop_id: str, display_name: str, base_type: str = "STRING",
                          description: str = None):
        """Quick add array property"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type(base_type)
        prop.set_array()
        if description:
            prop.set_description(description)
        self.properties.append(prop.build())
        return self

    def add_long_property(self, prop_id: str, display_name: str,
                         description: str = None, sortable: bool = False):
        """Quick add long (64-bit integer) property - for large IDs, timestamps in ms"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("LONG")
        if description:
            prop.set_description(description)
        if sortable:
            prop.set_sortable()
        self.properties.append(prop.build())
        return self

    def add_float_property(self, prop_id: str, display_name: str,
                          description: str = None, sortable: bool = False,
                          decimal_places: int = 2):
        """Quick add float (32-bit) property - for less precision than DOUBLE"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("FLOAT")
        prop.set_number_formatter(decimal_places)
        if description:
            prop.set_description(description)
        if sortable:
            prop.set_sortable()
        self.properties.append(prop.build())
        return self

    def add_date_property(self, prop_id: str, display_name: str,
                         description: str = None, sortable: bool = False,
                         format_str: str = "MM/dd/yyyy"):
        """Quick add date property (no time component) - for birth dates, event dates"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("DATE")
        prop.set_date_formatter(format_str)
        if description:
            prop.set_description(description)
        if sortable:
            prop.set_sortable()
        self.properties.append(prop.build())
        return self

    def add_timeseries_property(self, prop_id: str, display_name: str,
                                description: str = None):
        """Quick add time-dependent property - for values that change over time (stock prices, sensor readings)"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("TIME_DEPENDENT")
        if description:
            prop.set_description(description)
        self.properties.append(prop.build())
        return self

    def add_geohash_property(self, prop_id: str, display_name: str,
                            description: str = None, searchable: bool = False):
        """Quick add geohash property - for efficient proximity searches and hierarchical location data"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("GEOHASH")
        if description:
            prop.set_description(description)
        if searchable:
            prop.set_searchable().set_selectable()
        self.properties.append(prop.build())
        return self

    def add_geoshape_property(self, prop_id: str, display_name: str,
                             description: str = None):
        """Quick add geoshape property - for geographic shapes (boundaries, routes, coverage areas)"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("GEOSHAPE")
        if description:
            prop.set_description(description)
        self.properties.append(prop.build())
        return self

    def add_geopoint_property(self, prop_id: str, display_name: str,
                             description: str = None):
        """Quick add geopoint property - for single lat/long coordinates"""
        prop = PropertyBuilder(prop_id, None, display_name)
        prop.set_type("GEOPOINT")
        if description:
            prop.set_description(description)
        self.properties.append(prop.build())
        return self

    def build(self) -> Dict:
        """Build the object type JSON"""
        # Use first primary key as title
        title_property = self.primary_keys[0] if self.primary_keys else None

        obj_type = {
            "id": self.object_id,
            "rid": self.rid,
            "apiName": self.api_name,
            "status": {
                "type": "experimental",
                "experimental": {}
            },
            "redacted": None,
            "primaryKeys": self.primary_keys,
            "properties": self.properties,
            "datasources": [],
            "propertyValuePointerDatasourceMapping": {
                "timeSeriesConfig": {}
            },
            "onlyAllowPrivilegedEdits": False,
            "titlePropertyId": title_property,
            "displayMetadata": {
                "displayName": self.display_name,
                "pluralDisplayName": self.plural_name,
                "description": self.description,
                "visibility": "NORMAL",
                "groupDisplayName": None,
                "icon": {
                    "type": "blueprint",
                    "blueprint": {
                        "color": self.icon_color,
                        "locator": self.icon_locator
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
            "arePatchesEnabled": True,
            "targetStorageBackend": {
                "type": "objectStorageV2",
                "objectStorageV2": {}
            },
            "actionLogsRequired": False,
            "editsResolutionStrategies": {},
            "aliases": [],
            "stagedSchemaMigrations": {
                "migrations": {}
            },
            "migrationStatus": {
                "type": "migrationNotAttempted",
                "migrationNotAttempted": {}
            },
            "copyEditsWhenIndexingOnBranch": True,
            "interfaces": [],
            "typeGroups": self.type_group_rids,
            "trackEditHistory": False,
            "isHighScaleIndexingEnabled": False
        }
        return obj_type


class RelationshipBuilder:
    """Builder for one-to-many relationships"""

    def __init__(self, relation_id: str, one_type_rid: str, many_type_rid: str):
        self.rid = generate_rid("ontology", "relation")
        self.relation_id = relation_id
        self.one_type_rid = one_type_rid
        self.many_type_rid = many_type_rid
        self.one_to_many_link_name = "items"
        self.one_to_many_display = "Items"
        self.many_to_one_link_name = "parent"
        self.many_to_one_display = "Parent"

    def set_one_to_many_link(self, api_name: str, display_name: str):
        """Set the link from ONE to MANY (e.g., Supplier -> Parts)"""
        self.one_to_many_link_name = api_name
        self.one_to_many_display = display_name
        return self

    def set_many_to_one_link(self, api_name: str, display_name: str):
        """Set the link from MANY to ONE (e.g., Part -> Supplier)"""
        self.many_to_one_link_name = api_name
        self.many_to_one_display = display_name
        return self

    def build(self) -> Dict:
        """Build the relationship JSON"""
        return {
            "id": self.relation_id,
            "rid": self.rid,
            "status": {
                "type": "experimental",
                "experimental": {}
            },
            "description": None,
            "redacted": None,
            "definition": {
                "type": "oneToMany",
                "oneToMany": {
                    "oneToManyLinkMetadata": {
                        "apiName": self.one_to_many_link_name,
                        "displayMetadata": {
                            "displayName": self.one_to_many_display,
                            "visibility": "NORMAL"
                        },
                        "typeClasses": []
                    },
                    "manyToOneLinkMetadata": {
                        "apiName": self.many_to_one_link_name,
                        "displayMetadata": {
                            "displayName": self.many_to_one_display,
                            "visibility": "NORMAL"
                        },
                        "typeClasses": []
                    },
                    "oneType": self.one_type_rid,
                    "manyType": self.many_type_rid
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
            "arePatchesEnabled": True,
            "migrationStatus": {
                "type": "migrationNotAttempted",
                "migrationNotAttempted": {}
            }
        }


class ActionTypeBuilder:
    """Builder for action types"""

    def __init__(self, api_name: str):
        self.rid = generate_rid("actions", "action-type")
        self.api_name = api_name
        self.display_name = api_name
        self.description = None
        self.icon_color = "#27AE60"
        self.icon_locator = "document"
        self.parameters = []
        self.affected_object_types = []

    def set_display(self, display_name: str, description: str = None):
        """Set display metadata"""
        self.display_name = display_name
        self.description = description
        return self

    def set_icon(self, color: str, locator: str):
        """Set icon"""
        self.icon_color = color
        self.icon_locator = locator
        return self

    def add_object_ref_parameter(self, param_id: str, display_name: str,
                                 object_type_rid: str, description: str = None,
                                 required: bool = True):
        """Add object reference parameter"""
        param = {
            "parameter": {
                "rid": f"param-{param_id}",
                "displayMetadata": {
                    "displayName": display_name,
                    "description": description,
                    "typeClasses": []
                },
                "baseType": {
                    "type": "objectReference",
                    "objectReference": {
                        "objectTypeRid": object_type_rid
                    }
                },
                "required": {
                    "type": "required" if required else "notRequired",
                    f"{'required' if required else 'notRequired'}": {}
                }
            }
        }
        self.parameters.append(param)
        return self

    def add_object_list_parameter(self, param_id: str, display_name: str,
                                  object_type_rid: str, description: str = None,
                                  required: bool = True):
        """Add object reference list parameter"""
        param = {
            "parameter": {
                "rid": f"param-{param_id}",
                "displayMetadata": {
                    "displayName": display_name,
                    "description": description,
                    "typeClasses": []
                },
                "baseType": {
                    "type": "objectReferenceList",
                    "objectReferenceList": {
                        "objectTypeRid": object_type_rid
                    }
                },
                "required": {
                    "type": "required" if required else "notRequired",
                    f"{'required' if required else 'notRequired'}": {}
                }
            }
        }
        self.parameters.append(param)
        return self

    def add_string_parameter(self, param_id: str, display_name: str,
                            description: str = None, required: bool = True):
        """Add string parameter"""
        param = {
            "parameter": {
                "rid": f"param-{param_id}",
                "displayMetadata": {
                    "displayName": display_name,
                    "description": description,
                    "typeClasses": []
                },
                "baseType": {
                    "type": "string",
                    "string": {}
                },
                "required": {
                    "type": "required" if required else "notRequired",
                    f"{'required' if required else 'notRequired'}": {}
                }
            }
        }
        self.parameters.append(param)
        return self

    def add_number_parameter(self, param_id: str, display_name: str,
                            description: str = None, required: bool = True):
        """Add number parameter"""
        param = {
            "parameter": {
                "rid": f"param-{param_id}",
                "displayMetadata": {
                    "displayName": display_name,
                    "description": description,
                    "typeClasses": []
                },
                "baseType": {
                    "type": "number",
                    "number": {}
                },
                "required": {
                    "type": "required" if required else "notRequired",
                    f"{'required' if required else 'notRequired'}": {}
                }
            }
        }
        self.parameters.append(param)
        return self

    def set_affected_objects(self, object_type_rids: List[str]):
        """Set which object types this action affects"""
        self.affected_object_types = object_type_rids
        return self

    def build(self) -> Dict:
        """Build the action type JSON"""
        return {
            "rid": self.rid,
            "metadata": {
                "rid": self.rid,
                "apiName": self.api_name,
                "displayMetadata": {
                    "displayName": self.display_name,
                    "description": self.description,
                    "typeClasses": [],
                    "icon": {
                        "type": "blueprint",
                        "blueprint": {
                            "color": self.icon_color,
                            "locator": self.icon_locator
                        }
                    }
                },
                "parameterOrdering": [f"param-{i}" for i in range(len(self.parameters))],
                "formContentInOrder": self.parameters,
                "entities": {
                    "affectedObjectTypes": self.affected_object_types,
                    "affectedLinkTypes": [],
                    "affectedInterfaceTypes": [],
                    "typeGroups": []
                },
                "status": {
                    "type": "experimental",
                    "experimental": {}
                },
                "branchSettings": {
                    "functionsWithExternalCallsMode": {
                        "type": "disableFunctionsWithExternalCallsOnBranches",
                        "disableFunctionsWithExternalCallsOnBranches": {}
                    },
                    "notificationsMode": {
                        "type": "disableNotificationsOnBranches",
                        "disableNotificationsOnBranches": {}
                    },
                    "webhooksMode": {
                        "type": "disableWebhooksOnBranches",
                        "disableWebhooksOnBranches": {}
                    }
                },
                "notificationSettings": {
                    "allNotificationRenderingMustSucceed": {
                        "value": False
                    }
                },
                "provenance": None,
                "stagingMediaSetRid": None,
                "actionApplyClientSettings": None,
                "actionLogConfiguration": None
            },
            "actionTypeLogic": {
                "logic": {},
                "validation": {
                    "actionTypeLevelValidationV2": {
                        "rules": {},
                        "ordering": []
                    }
                },
                "notifications": [],
                "revert": None,
                "webhooks": None
            }
        }


class TypeGroupBuilder:
    """Builder for type groups"""

    def __init__(self, group_id: str, api_name: str, display_name: str):
        self.rid = generate_rid("ontology", "type-group")
        self.group_id = group_id
        self.api_name = api_name
        self.display_name = display_name
        self.description = None
        self.icon_color = "#8E44AD"
        self.icon_locator = "folder-close"

    def set_description(self, description: str):
        """Set description"""
        self.description = description
        return self

    def set_icon(self, color: str, locator: str):
        """Set icon"""
        self.icon_color = color
        self.icon_locator = locator
        return self

    def build(self) -> Dict:
        """Build the type group JSON"""
        return {
            "rid": self.rid,
            "id": self.group_id,
            "apiName": self.api_name,
            "displayMetadata": {
                "displayName": self.display_name,
                "description": self.description,
                "icon": {
                    "type": "blueprint",
                    "blueprint": {
                        "color": self.icon_color,
                        "locator": self.icon_locator
                    }
                }
            },
            "status": {
                "type": "experimental",
                "experimental": {}
            }
        }


class OntologyBuilder:
    """Main ontology builder"""

    def __init__(self, name: str = "My Ontology"):
        self.name = name
        self.object_types = []
        self.relations = []
        self.action_types = []
        self.type_groups = []
        self._object_type_map = {}  # Map API name to RID

    def add_type_group(self, group_id: str, api_name: str, display_name: str,
                      description: str = None, icon_color: str = "#8E44AD",
                      icon_locator: str = "folder-close") -> TypeGroupBuilder:
        """Add a type group"""
        builder = TypeGroupBuilder(group_id, api_name, display_name)
        if description:
            builder.set_description(description)
        builder.set_icon(icon_color, icon_locator)

        group_json = builder.build()
        self.type_groups.append(group_json)
        return builder

    def add_object_type(self, api_name: str, object_id: str, primary_key: str,
                       type_group_rid: Optional[str] = None) -> ObjectTypeBuilder:
        """Add an object type"""
        builder = ObjectTypeBuilder(api_name, object_id, primary_key, type_group_rid)
        self.object_types.append(builder)
        self._object_type_map[api_name] = builder.rid
        return builder

    def add_relationship(self, relation_id: str, one_type_api_name: str, many_type_api_name: str) -> RelationshipBuilder:
        """Add a one-to-many relationship"""
        one_rid = self._object_type_map.get(one_type_api_name)
        many_rid = self._object_type_map.get(many_type_api_name)

        if not one_rid:
            raise ValueError(f"Object type '{one_type_api_name}' not found")
        if not many_rid:
            raise ValueError(f"Object type '{many_type_api_name}' not found")

        builder = RelationshipBuilder(relation_id, one_rid, many_rid)
        self.relations.append(builder)
        return builder

    def add_action_type(self, api_name: str) -> ActionTypeBuilder:
        """Add an action type"""
        builder = ActionTypeBuilder(api_name)
        self.action_types.append(builder)
        return builder

    def get_object_rid(self, api_name: str) -> str:
        """Get RID for an object type by API name"""
        return self._object_type_map.get(api_name)

    def build(self) -> Dict:
        """Build the complete ontology JSON"""
        return {
            "version": 2,
            "objectTypes": [obj.build() for obj in self.object_types],
            "relations": [rel.build() for rel in self.relations],
            "actionTypes": [action.build() for action in self.action_types],
            "interfaces": [],
            "sharedProperties": [],
            "typeGroups": self.type_groups
        }

    def export(self, filename: str):
        """Export ontology to JSON file"""
        ontology = self.build()

        with open(filename, 'w') as f:
            json.dump(ontology, f, indent=2)

        print(f"✓ Ontology exported to: {filename}")
        print(f"  Object Types: {len(self.object_types)}")
        print(f"  Relationships: {len(self.relations)}")
        print(f"  Action Types: {len(self.action_types)}")
        print(f"  Type Groups: {len(self.type_groups)}")


# Example usage
if __name__ == "__main__":
    # Create builder
    builder = OntologyBuilder("Supply Chain Example")

    # Add type group
    type_group = builder.add_type_group(
        "supply_chain",
        "SupplyChain",
        "Supply Chain",
        "Supply chain management objects",
        "#8E44AD",
        "truck"
    )

    # Add Part object type
    part = builder.add_object_type(
        "Part",
        "mycompany.parts",
        "part_id",
        type_group.rid
    )
    part.set_display("Part", "Parts", "Manufacturing parts in inventory")
    part.set_icon("#4C90F0", "cube")
    part.add_string_property("part_id", "Part ID", searchable=True, sortable=True)
    part.add_string_property("part_name", "Part Name", searchable=True)
    part.add_string_property("description", "Description")
    part.add_double_property("unit_cost", "Unit Cost", sortable=True, decimal_places=2)
    part.add_integer_property("stock_quantity", "Stock Quantity", sortable=True)

    # Add Supplier object type
    supplier = builder.add_object_type(
        "Supplier",
        "mycompany.suppliers",
        "supplier_id",
        type_group.rid
    )
    supplier.set_display("Supplier", "Suppliers", "Parts suppliers")
    supplier.set_icon("#E74C3C", "shop")
    supplier.add_string_property("supplier_id", "Supplier ID", searchable=True, sortable=True)
    supplier.add_string_property("supplier_name", "Supplier Name", searchable=True)
    supplier.add_string_property("contact_email", "Contact Email")
    supplier.add_double_property("rating", "Rating", description="Supplier quality rating (1-5)", decimal_places=1)

    # Add relationship: Supplier -> Parts
    rel = builder.add_relationship("part_supplier", "Supplier", "Part")
    rel.set_one_to_many_link("suppliedParts", "Supplied Parts")
    rel.set_many_to_one_link("supplier", "Supplier")

    # Export
    builder.export("generated_ontology.json")
    print("\n✓ Example ontology generated!")
