# Palantir Ontology Templates

Copy-paste JSON snippets for common ontology patterns.

**Note:** Remember to:
1. Replace UUIDs with actual unique values (use `python3 -c "import uuid; print(uuid.uuid4())"`)
2. Update RIDs to match your UUIDs
3. Customize field values for your use case

---

## Table of Contents
- [Object Types](#object-types)
- [Properties](#properties)
- [Relationships](#relationships)
- [Action Types](#action-types)
- [Type Groups](#type-groups)
- [Complete Minimal Examples](#complete-minimal-examples)

---

## Object Types

### Minimal Object Type

```json
{
  "id": "mycompany.my_object",
  "rid": "ri.ontology.main.object-type.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "apiName": "MyObject",
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "redacted": null,
  "primaryKeys": ["id"],
  "properties": [],
  "datasources": [],
  "propertyValuePointerDatasourceMapping": {
    "timeSeriesConfig": {}
  },
  "onlyAllowPrivilegedEdits": false,
  "titlePropertyId": "id",
  "displayMetadata": {
    "displayName": "My Object",
    "pluralDisplayName": "My Objects",
    "description": "Description of my object",
    "visibility": "NORMAL",
    "groupDisplayName": null,
    "icon": {
      "type": "blueprint",
      "blueprint": {
        "color": "#4C90F0",
        "locator": "cube"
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
  "arePatchesEnabled": true,
  "targetStorageBackend": {
    "type": "objectStorageV2",
    "objectStorageV2": {}
  },
  "actionLogsRequired": false,
  "editsResolutionStrategies": {},
  "aliases": [],
  "stagedSchemaMigrations": {
    "migrations": {}
  },
  "migrationStatus": {
    "type": "migrationNotAttempted",
    "migrationNotAttempted": {}
  },
  "copyEditsWhenIndexingOnBranch": true,
  "interfaces": [],
  "typeGroups": [],
  "trackEditHistory": false,
  "isHighScaleIndexingEnabled": false
}
```

---

## Properties

### String Property

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "my_field",
  "apiName": "myField",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "My Field",
    "description": "Description of this field",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "STRING"
  },
  "type": "singular",
  "indexedForSearch": true,
  "renderHints": ["SELECTABLE", "SORTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": true,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

### Integer Property

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "count",
  "apiName": "count",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Count",
    "description": null,
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "INTEGER"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": ["SORTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

### Double/Float Property with Formatter

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "price",
  "apiName": "price",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Price",
    "description": "Price in USD",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "DOUBLE"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": ["SORTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": {
    "type": "number",
    "number": {
      "base": {
        "useGrouping": true,
        "minimumFractionDigits": 2,
        "maximumFractionDigits": 2
      }
    }
  },
  "source": null,
  "primaryKeyMapping": {}
}
```

### Timestamp Property with Date Formatter

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "created_at",
  "apiName": "createdAt",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Created At",
    "description": "Creation timestamp",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "TIMESTAMP"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": ["SORTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": {
    "type": "timestamp",
    "timestamp": {
      "format": {
        "type": "stringFormat",
        "stringFormat": "MM/dd/yyyy HH:mm:ss"
      },
      "displayTimezone": {
        "type": "user",
        "user": {}
      }
    }
  },
  "source": null,
  "primaryKeyMapping": {}
}
```

### Boolean Property

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "is_active",
  "apiName": "isActive",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Is Active",
    "description": "Whether this item is active",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "BOOLEAN"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": ["SELECTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

### Array Property

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "tags",
  "apiName": "tags",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Tags",
    "description": "List of tags",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "STRING"
  },
  "type": "array",
  "indexedForSearch": true,
  "renderHints": ["SELECTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

### Long Property (64-bit Integer)

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "large_id",
  "apiName": "largeId",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Large ID",
    "description": "Large 64-bit integer identifier",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "LONG"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": ["SORTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

### Float Property (32-bit)

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "measurement",
  "apiName": "measurement",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Measurement",
    "description": "32-bit float measurement value",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "FLOAT"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": ["SORTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": {
    "type": "number",
    "number": {
      "base": {
        "useGrouping": true,
        "minimumFractionDigits": 2,
        "maximumFractionDigits": 2
      }
    }
  },
  "source": null,
  "primaryKeyMapping": {}
}
```

### Date Property (Date Only, No Time)

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "birth_date",
  "apiName": "birthDate",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Birth Date",
    "description": "Date of birth (no time component)",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "DATE"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": ["SORTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": {
    "type": "timestamp",
    "timestamp": {
      "format": {
        "type": "stringFormat",
        "stringFormat": "MM/dd/yyyy"
      },
      "displayTimezone": {
        "type": "user",
        "user": {}
      }
    }
  },
  "source": null,
  "primaryKeyMapping": {}
}
```

### Time-Dependent Property (Time Series)

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "stock_price",
  "apiName": "stockPrice",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Stock Price",
    "description": "Stock price over time (time-series data)",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "TIME_DEPENDENT"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": [],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

### GeoHash Property

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "location_hash",
  "apiName": "locationHash",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Location Hash",
    "description": "Geospatial hash for efficient proximity searches",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "GEOHASH"
  },
  "type": "singular",
  "indexedForSearch": true,
  "renderHints": ["SELECTABLE"],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

### GeoShape Property

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "coverage_area",
  "apiName": "coverageArea",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Coverage Area",
    "description": "Geographic boundary or shape (polygon, route, etc.)",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "GEOSHAPE"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": [],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

### GeoPoint Property

```json
{
  "rid": "ri.ontology.main.property.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "location",
  "apiName": "location",
  "sharedPropertyTypeApiName": null,
  "sharedPropertyTypeRid": null,
  "displayMetadata": {
    "displayName": "Location",
    "description": "Geographic point (latitude/longitude)",
    "visibility": "NORMAL"
  },
  "baseType": {
    "type": "GEOPOINT"
  },
  "type": "singular",
  "indexedForSearch": false,
  "renderHints": [],
  "typeClasses": [],
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "searchCapabilities": {
    "wildcardOptimized": false,
    "fullTextRegex": false
  },
  "inlineAction": null,
  "ruleSetBinding": null,
  "baseFormatter": null,
  "source": null,
  "primaryKeyMapping": {}
}
```

---

## Relationships

### One-to-Many Relationship

```json
{
  "id": "parent_to_children",
  "rid": "ri.ontology.main.relation.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "description": null,
  "redacted": null,
  "definition": {
    "type": "oneToMany",
    "oneToMany": {
      "oneToManyLinkMetadata": {
        "apiName": "children",
        "displayMetadata": {
          "displayName": "Children",
          "visibility": "NORMAL"
        },
        "typeClasses": []
      },
      "manyToOneLinkMetadata": {
        "apiName": "parent",
        "displayMetadata": {
          "displayName": "Parent",
          "visibility": "NORMAL"
        },
        "typeClasses": []
      },
      "oneType": "ri.ontology.main.object-type.PARENT_RID_HERE",
      "manyType": "ri.ontology.main.object-type.CHILD_RID_HERE"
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
  "arePatchesEnabled": true,
  "migrationStatus": {
    "type": "migrationNotAttempted",
    "migrationNotAttempted": {}
  }
}
```

---

## Action Types

### Minimal Action Type

```json
{
  "rid": "ri.actions.main.action-type.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "metadata": {
    "rid": "ri.actions.main.action-type.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "apiName": "MyAction",
    "displayMetadata": {
      "displayName": "My Action",
      "description": "Description of what this action does",
      "typeClasses": [],
      "icon": {
        "type": "blueprint",
        "blueprint": {
          "color": "#27AE60",
          "locator": "document"
        }
      }
    },
    "parameterOrdering": [],
    "formContentInOrder": [],
    "entities": {
      "affectedObjectTypes": [],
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
        "value": false
      }
    },
    "provenance": null,
    "stagingMediaSetRid": null,
    "actionApplyClientSettings": null,
    "actionLogConfiguration": null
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
    "revert": null,
    "webhooks": null
  }
}
```

### Action Parameter - Object Reference

```json
{
  "parameter": {
    "rid": "param-object-ref",
    "displayMetadata": {
      "displayName": "Select Object",
      "description": "Choose an object from the list",
      "typeClasses": []
    },
    "baseType": {
      "type": "objectReference",
      "objectReference": {
        "objectTypeRid": "ri.ontology.main.object-type.TARGET_OBJECT_RID"
      }
    },
    "required": {
      "type": "required",
      "required": {}
    }
  }
}
```

### Action Parameter - Object List

```json
{
  "parameter": {
    "rid": "param-object-list",
    "displayMetadata": {
      "displayName": "Select Objects",
      "description": "Choose multiple objects",
      "typeClasses": []
    },
    "baseType": {
      "type": "objectReferenceList",
      "objectReferenceList": {
        "objectTypeRid": "ri.ontology.main.object-type.TARGET_OBJECT_RID"
      }
    },
    "required": {
      "type": "required",
      "required": {}
    }
  }
}
```

### Action Parameter - String Input

```json
{
  "parameter": {
    "rid": "param-string",
    "displayMetadata": {
      "displayName": "Name",
      "description": "Enter a name",
      "typeClasses": []
    },
    "baseType": {
      "type": "string",
      "string": {}
    },
    "required": {
      "type": "required",
      "required": {}
    }
  }
}
```

### Action Parameter - Number Input

```json
{
  "parameter": {
    "rid": "param-number",
    "displayMetadata": {
      "displayName": "Amount",
      "description": "Enter an amount",
      "typeClasses": []
    },
    "baseType": {
      "type": "number",
      "number": {}
    },
    "required": {
      "type": "required",
      "required": {}
    }
  }
}
```

---

## Type Groups

### Type Group

```json
{
  "rid": "ri.ontology.main.type-group.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "id": "my_group",
  "apiName": "MyGroup",
  "displayMetadata": {
    "displayName": "My Group",
    "description": "Group description",
    "icon": {
      "type": "blueprint",
      "blueprint": {
        "color": "#8E44AD",
        "locator": "folder-close"
      }
    }
  },
  "status": {
    "type": "experimental",
    "experimental": {}
  }
}
```

---

## Complete Minimal Examples

### Complete Minimal Ontology (1 Object Type)

```json
{
  "version": 2,
  "objectTypes": [
    {
      "id": "mycompany.items",
      "rid": "ri.ontology.main.object-type.12345678-1234-1234-1234-123456789012",
      "apiName": "Item",
      "status": {
        "type": "experimental",
        "experimental": {}
      },
      "redacted": null,
      "primaryKeys": ["item_id"],
      "properties": [
        {
          "rid": "ri.ontology.main.property.11111111-1111-1111-1111-111111111111",
          "id": "item_id",
          "apiName": "itemId",
          "sharedPropertyTypeApiName": null,
          "sharedPropertyTypeRid": null,
          "displayMetadata": {
            "displayName": "Item ID",
            "description": "Unique identifier",
            "visibility": "NORMAL"
          },
          "baseType": {
            "type": "STRING"
          },
          "type": "singular",
          "indexedForSearch": true,
          "renderHints": ["SELECTABLE", "SORTABLE"],
          "typeClasses": [],
          "status": {
            "type": "experimental",
            "experimental": {}
          },
          "searchCapabilities": {
            "wildcardOptimized": false,
            "fullTextRegex": false
          },
          "inlineAction": null,
          "ruleSetBinding": null,
          "baseFormatter": null,
          "source": null,
          "primaryKeyMapping": {}
        },
        {
          "rid": "ri.ontology.main.property.22222222-2222-2222-2222-222222222222",
          "id": "name",
          "apiName": "name",
          "sharedPropertyTypeApiName": null,
          "sharedPropertyTypeRid": null,
          "displayMetadata": {
            "displayName": "Name",
            "description": "Item name",
            "visibility": "NORMAL"
          },
          "baseType": {
            "type": "STRING"
          },
          "type": "singular",
          "indexedForSearch": true,
          "renderHints": ["SELECTABLE", "SORTABLE"],
          "typeClasses": [],
          "status": {
            "type": "experimental",
            "experimental": {}
          },
          "searchCapabilities": {
            "wildcardOptimized": true,
            "fullTextRegex": false
          },
          "inlineAction": null,
          "ruleSetBinding": null,
          "baseFormatter": null,
          "source": null,
          "primaryKeyMapping": {}
        }
      ],
      "datasources": [],
      "propertyValuePointerDatasourceMapping": {
        "timeSeriesConfig": {}
      },
      "onlyAllowPrivilegedEdits": false,
      "titlePropertyId": "name",
      "displayMetadata": {
        "displayName": "Item",
        "pluralDisplayName": "Items",
        "description": "Simple items",
        "visibility": "NORMAL",
        "groupDisplayName": null,
        "icon": {
          "type": "blueprint",
          "blueprint": {
            "color": "#4C90F0",
            "locator": "cube"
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
      "arePatchesEnabled": true,
      "targetStorageBackend": {
        "type": "objectStorageV2",
        "objectStorageV2": {}
      },
      "actionLogsRequired": false,
      "editsResolutionStrategies": {},
      "aliases": [],
      "stagedSchemaMigrations": {
        "migrations": {}
      },
      "migrationStatus": {
        "type": "migrationNotAttempted",
        "migrationNotAttempted": {}
      },
      "copyEditsWhenIndexingOnBranch": true,
      "interfaces": [],
      "typeGroups": [],
      "trackEditHistory": false,
      "isHighScaleIndexingEnabled": false
    }
  ],
  "relations": [],
  "actionTypes": [],
  "interfaces": [],
  "sharedProperties": [],
  "typeGroups": []
}
```

---

## Icon Locators Reference

Common Blueprint icon locators you can use:

| Locator | Description |
|---------|-------------|
| `"cube"` | Box/container icon |
| `"person"` | Person/user icon |
| `"document"` | Document icon |
| `"tag"` | Tag/label icon |
| `"timeline"` | Timeline/process icon |
| `"shop"` | Store/building icon |
| `"truck"` | Vehicle/transport icon |
| `"folder-close"` | Folder icon |
| `"database"` | Database icon |
| `"cog"` | Settings/gear icon |
| `"build"` | Build/construction icon |
| `"calendar"` | Calendar icon |
| `"envelope"` | Email/message icon |
| `"th"` | Grid/table icon |
| `"list"` | List icon |

---

## Color Palette Reference

Common colors for icons:

| Color | Hex | Use Case |
|-------|-----|----------|
| Blue | `#4C90F0` | General objects, data |
| Red | `#E74C3C` | Alerts, critical items |
| Green | `#27AE60` | Actions, success states |
| Purple | `#8E44AD` | Groups, categories |
| Orange | `#F39C12` | Warnings, pending items |
| Gray | `#95A5A6` | Disabled, inactive items |
| Cyan | `#3498DB` | Info, reference items |

---

## Quick Reference

**Generate UUID:**
```bash
python3 -c "import uuid; print(uuid.uuid4())"
```

**Validate your ontology:**
```bash
python3 ontology_validator.py your_ontology.json
```

**Use the generator instead:**
```bash
python3 ontology_generator.py
```

---

## Next Steps

1. Copy a template
2. Replace UUIDs (generate with command above)
3. Customize fields
4. Validate with validator
5. Import into Palantir Foundry

For more details, see [ONTOLOGY_GUIDE.md](ONTOLOGY_GUIDE.md)
