# Palantir Ontology Structure Guide

Complete reference for understanding and creating Palantir Foundry ontology JSON files.

---

## Table of Contents
1. [Overview](#overview)
2. [Root Structure](#root-structure)
3. [Object Types](#object-types)
4. [Properties](#properties)
5. [Relationships/Links](#relationshipslinks)
6. [Action Types](#action-types)
7. [Type Groups](#type-groups)
8. [Complete Example](#complete-example)

---

## Overview

A Palantir ontology defines the data model for your application:
- **Object Types**: Core entities (like "Part", "Supplier", "Employee")
- **Properties**: Fields on objects (like "part_name", "unit_cost")
- **Relationships**: Connections between object types (like "Part supplied_by Supplier")
- **Action Types**: User workflows/actions (like "CreatePurchaseOrder")
- **Type Groups**: Organizational groupings for UI

---

## Root Structure

Every ontology JSON has this top-level structure:

```json
{
  "version": 2,
  "objectTypes": [],
  "relations": [],
  "actionTypes": [],
  "interfaces": [],
  "sharedProperties": [],
  "typeGroups": []
}
```

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `version` | int | ✅ | Ontology schema version (use `2`) |
| `objectTypes` | array | ✅ | List of object type definitions |
| `relations` | array | ✅ | List of relationship definitions |
| `actionTypes` | array | ❌ | User actions/workflows |
| `interfaces` | array | ❌ | Shared interfaces (advanced) |
| `sharedProperties` | array | ❌ | Reusable property definitions |
| `typeGroups` | array | ❌ | UI organizational groups |

---

## Object Types

Object types are the core entities in your ontology (e.g., Part, Supplier, Employee).

### Minimal Object Type

```json
{
  "id": "mycompany.parts",
  "rid": "ri.ontology.main.object-type.550e8400-e29b-41d4-a716-446655440000",
  "apiName": "Part",
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "primaryKeys": ["part_id"],
  "properties": [],
  "displayMetadata": {
    "displayName": "Part",
    "pluralDisplayName": "Parts",
    "description": "Physical manufacturing part",
    "visibility": "NORMAL",
    "icon": {
      "type": "blueprint",
      "blueprint": {
        "color": "#4C90F0",
        "locator": "cube"
      }
    }
  }
}
```

### Key Fields

#### Core Identity

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `id` | string | ✅ | Unique dotted ID | `"mycompany.parts"` |
| `rid` | string | ✅ | Palantir Resource ID | `"ri.ontology.main.object-type.{UUID}"` |
| `apiName` | string | ✅ | CamelCase API name | `"Part"` |
| `status` | object | ✅ | Object status | `{"type": "experimental", "experimental": {}}` |

#### Data Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `primaryKeys` | string[] | ✅ | Field names that uniquely identify instances |
| `properties` | array | ✅ | List of property definitions (see Properties section) |
| `aliases` | string[] | ❌ | Alternative names |

#### UI & Display

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `displayMetadata` | object | ✅ | UI display configuration |
| `displayMetadata.displayName` | string | ✅ | Singular display name |
| `displayMetadata.pluralDisplayName` | string | ✅ | Plural display name |
| `displayMetadata.description` | string | ❌ | Human-readable description |
| `displayMetadata.visibility` | string | ✅ | `"NORMAL"` or `"HIDDEN"` |
| `displayMetadata.icon` | object | ❌ | Icon configuration |

#### Storage & Configuration

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `datasources` | array | ❌ | Data source mappings |
| `entityConfig` | object | ❌ | Storage backend configuration |
| `targetStorageBackend` | object | ❌ | Storage type (usually `objectStorageV2`) |
| `typeGroups` | string[] | ❌ | Type group RIDs this belongs to |

### Status Types

Palantir Foundry supports **3 status types** for object types and properties:

```json
// Experimental (for development/testing)
{"type": "experimental", "experimental": {}}
// Use for: New types being developed, beta features, testing

// Editable (production-ready)
{"type": "editable", "editable": {}}
// Use for: Production types that can be modified

// Example (sample/demo data)
{"type": "example", "example": {}}
// Use for: Example ontologies, demo data, training materials
```

**Recommended usage:**
- Start with `experimental` during development
- Move to `editable` when ready for production
- Use `example` for demo/training ontologies exported from Foundry

### Icon Configuration

```json
{
  "type": "blueprint",
  "blueprint": {
    "color": "#4C90F0",     // Hex color
    "locator": "cube"       // Icon name
  }
}
```

**Common Blueprint Icons:**
- `"cube"` - Box/container
- `"person"` - Person/user
- `"document"` - Document
- `"tag"` - Tag/label
- `"timeline"` - Timeline/process
- `"shop"` - Store/building
- `"truck"` - Vehicle/transport

---

## Properties

Properties are fields on object types (e.g., "part_name", "unit_cost", "created_at").

### Minimal Property

```json
{
  "rid": "ri.ontology.main.property.550e8400-e29b-41d4-a716-446655440001",
  "id": "part_name",
  "apiName": "partName",
  "displayMetadata": {
    "displayName": "Part Name",
    "description": "The name of the part",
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
  }
}
```

### Key Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `rid` | string | ✅ | Unique property resource ID |
| `id` | string | ✅ | Property identifier (snake_case) |
| `apiName` | string | ✅ | CamelCase API name |
| `baseType` | object | ✅ | Data type (see Base Types) |
| `type` | string | ✅ | `"singular"` or `"array"` |
| `displayMetadata` | object | ✅ | Display configuration |
| `indexedForSearch` | bool | ✅ | Enable search indexing |
| `status` | object | ✅ | Property status |

### Base Types

Palantir Foundry supports **13 base types** for properties:

#### Numeric Types

```json
// INTEGER - 32-bit signed integer
{"type": "INTEGER"}
// Use for: Small counts, enum values, status codes (max: ~2 billion)

// LONG - 64-bit signed integer
{"type": "LONG"}
// Use for: Large IDs (>2 billion), timestamps in milliseconds, large counters

// FLOAT - 32-bit floating point
{"type": "FLOAT"}
// Use for: Measurements with less precision, memory-constrained scenarios

// DOUBLE - 64-bit floating point
{"type": "DOUBLE"}
// Use for: High-precision measurements, financial calculations, scientific data
```

**When to use LONG vs INTEGER:**
- Use `LONG` for timestamps in milliseconds, database IDs, large counters
- Use `INTEGER` for counts, enums, small IDs, status codes

**When to use FLOAT vs DOUBLE:**
- Use `DOUBLE` (default) for most decimal values
- Use `FLOAT` only when memory constraints matter or precision less critical

#### Text Types

```json
// STRING - Text data
{"type": "STRING"}
// Use for: Names, descriptions, codes, URLs, any text data

// BOOLEAN - True/false values
{"type": "BOOLEAN"}
// Use for: Flags, yes/no fields, enabled/disabled states
```

#### Date/Time Types

```json
// TIMESTAMP - Date and time with timezone
{"type": "TIMESTAMP"}
// Use for: Created/updated timestamps, datetime fields with time component

// DATE - Date only (no time component)
{"type": "DATE"}
// Use for: Birth dates, event dates, anniversary dates (no time needed)

// TIME_DEPENDENT - Time-series data
{"type": "TIME_DEPENDENT"}
// Use for: Values that change over time (stock prices, sensor readings, metrics)
```

**When to use DATE vs TIMESTAMP:**
- Use `DATE` for dates without time (birthdays, event dates)
- Use `TIMESTAMP` for datetime with time component (created_at, logged_at)

**TIME_DEPENDENT use cases:**
- Stock prices over time
- Sensor readings and telemetry
- Historical metrics
- Property values that evolve (position tracking, status history)

#### Geospatial Types

```json
// GEOPOINT - Single latitude/longitude coordinate
{"type": "GEOPOINT"}
// Use for: Single locations, addresses, points of interest

// GEOHASH - Geospatial hash encoding (string)
{"type": "GEOHASH"}
// Use for: Efficient proximity searches, hierarchical location data, URL-friendly encoding

// GEOSHAPE - Geographic shapes (polygons, lines, etc.)
{"type": "GEOSHAPE"}
// Use for: Boundaries (countries, states), routes (flight paths), coverage areas
```

**When to use geospatial types:**
- Use `GEOPOINT` for single lat/long coordinates
- Use `GEOHASH` for efficient proximity queries and location hierarchies
- Use `GEOSHAPE` for areas, boundaries, routes, and complex shapes

**Real-world pattern:** Often all three are used together:
- `GEOPOINT` - Exact location (lat/long)
- `GEOHASH` - For efficient searching
- `GEOSHAPE` - For service area or boundary

#### Array Type

```json
// ARRAY - Can be used as baseType
{"type": "ARRAY", "arrayTypeBase": {"type": "STRING"}}
// Note: More commonly set via property.type = "array"
```

### Array Properties

For list/array fields:

```json
{
  "id": "tags",
  "apiName": "tags",
  "type": "array",  // ← Array type here
  "baseType": {
    "type": "STRING"
  },
  ...
}
```

### Render Hints

Control UI behavior:

```json
"renderHints": [
  "SELECTABLE",  // Can filter by this field
  "SORTABLE"     // Can sort by this field
]
```

### Search Capabilities

```json
"searchCapabilities": {
  "wildcardOptimized": false,    // Supports wildcard search
  "fullTextRegex": false        // Supports regex search
}
```

### Formatters (Optional)

Format display values:

```json
// Timestamp formatter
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
}

// Number formatter
"baseFormatter": {
  "type": "number",
  "number": {
    "base": {
      "useGrouping": true,
      "minimumFractionDigits": 2,
      "maximumFractionDigits": 2
    }
  }
}
```

---

## Relationships/Links

Relationships connect object types (e.g., "Part supplied_by Supplier").

### One-to-Many Relationship

"One Supplier has many Parts"

```json
{
  "id": "supplier_to_parts",
  "rid": "ri.ontology.main.relation.550e8400-e29b-41d4-a716-446655440010",
  "status": {
    "type": "experimental",
    "experimental": {}
  },
  "definition": {
    "type": "oneToMany",
    "oneToMany": {
      "oneToManyLinkMetadata": {
        "apiName": "suppliedParts",
        "displayMetadata": {
          "displayName": "Supplied Parts",
          "visibility": "NORMAL"
        },
        "typeClasses": []
      },
      "manyToOneLinkMetadata": {
        "apiName": "supplier",
        "displayMetadata": {
          "displayName": "Supplier",
          "visibility": "NORMAL"
        },
        "typeClasses": []
      },
      "oneType": "ri.ontology.main.object-type.{SUPPLIER_RID}",
      "manyType": "ri.ontology.main.object-type.{PART_RID}"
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

### Relationship Anatomy

| Field | Description |
|-------|-------------|
| `oneToManyLinkMetadata` | Link from One side (Supplier → Parts) |
| `manyToOneLinkMetadata` | Link from Many side (Part → Supplier) |
| `oneType` | RID of the "one" object type |
| `manyType` | RID of the "many" object type |

### Link Metadata

```json
{
  "apiName": "supplier",         // API property name
  "displayMetadata": {
    "displayName": "Supplier",   // UI display name
    "visibility": "NORMAL"
  },
  "typeClasses": []              // Type classes (usually empty)
}
```

---

## Action Types

Action Types define user workflows and operations (e.g., "CreatePurchaseOrder", "ApprovePart").

### Minimal Action Type

```json
{
  "rid": "ri.actions.main.action-type.550e8400-e29b-41d4-a716-446655440020",
  "metadata": {
    "rid": "ri.actions.main.action-type.550e8400-e29b-41d4-a716-446655440020",
    "apiName": "CreatePurchaseOrder",
    "displayMetadata": {
      "displayName": "Create Purchase Order",
      "description": "Create a new purchase order for parts",
      "typeClasses": [],
      "icon": {
        "type": "blueprint",
        "blueprint": {
          "color": "#27AE60",
          "locator": "document"
        }
      }
    },
    "parameterOrdering": ["supplier_id", "part_id", "quantity"],
    "formContentInOrder": [],
    "entities": {
      "affectedObjectTypes": ["PurchaseOrder"],
      "affectedLinkTypes": [],
      "affectedInterfaceTypes": [],
      "typeGroups": []
    },
    "status": {
      "type": "experimental",
      "experimental": {}
    },
    "branchSettings": {
      "functionsWithExternalCallsMode": {},
      "notificationsMode": {},
      "webhooksMode": {}
    },
    "notificationSettings": {},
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

### Parameters

Define inputs for the action:

```json
{
  "parameter": {
    "rid": "param-001",
    "displayMetadata": {
      "displayName": "Supplier",
      "description": "The supplier to order from"
    },
    "baseType": {
      "type": "objectReference",
      "objectReference": {
        "objectTypeRid": "ri.ontology.main.object-type.{SUPPLIER_RID}"
      }
    },
    "required": true
  }
}
```

### Parameter Types

```json
// Object reference (select an object)
{
  "type": "objectReference",
  "objectReference": {
    "objectTypeRid": "ri.ontology.main.object-type.{RID}"
  }
}

// String input
{"type": "string"}

// Number input
{"type": "number"}

// Boolean checkbox
{"type": "boolean"}

// Date picker
{"type": "date"}

// Array of objects
{
  "type": "objectReferenceList",
  "objectReferenceList": {
    "objectTypeRid": "ri.ontology.main.object-type.{RID}"
  }
}
```

---

## Type Groups

Type Groups organize object types and actions in the UI.

```json
{
  "rid": "ri.ontology.main.type-group.550e8400-e29b-41d4-a716-446655440030",
  "id": "supply_chain",
  "apiName": "SupplyChain",
  "displayMetadata": {
    "displayName": "Supply Chain",
    "description": "Supply chain management objects",
    "icon": {
      "type": "blueprint",
      "blueprint": {
        "color": "#8E44AD",
        "locator": "truck"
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

## Complete Example

See `supply_chain_example.json` for a complete working example with:
- 3 Object Types (Part, Supplier, PurchaseOrder)
- Properties with different types
- Relationships between objects
- 1 Action Type (CreatePurchaseOrder)
- Type Group for organization

---

## Resource IDs (RIDs)

All entities need unique Resource IDs in this format:

```
ri.{service}.{environment}.{type}.{uuid}
```

**Examples:**
```
ri.ontology.main.object-type.550e8400-e29b-41d4-a716-446655440000
ri.ontology.main.property.550e8400-e29b-41d4-a716-446655440001
ri.ontology.main.relation.550e8400-e29b-41d4-a716-446655440010
ri.actions.main.action-type.550e8400-e29b-41d4-a716-446655440020
```

**Service Types:**
- `ontology` - Object types, properties, relations
- `actions` - Action types
- `highbury` - Storage cluster

**Type Identifiers:**
- `object-type`
- `property`
- `relation`
- `action-type`
- `type-group`

Generate UUIDs using: `python3 -c "import uuid; print(uuid.uuid4())"`

---

## Best Practices

### 1. Naming Conventions

| Element | Format | Example |
|---------|--------|---------|
| Object ID | lowercase.dots | `mycompany.parts` |
| Object API Name | PascalCase | `Part` |
| Property ID | snake_case | `part_name` |
| Property API Name | camelCase | `partName` |
| Relation API Name | camelCase | `supplier`, `suppliedParts` |

### 2. Primary Keys

- Use a single unique identifier field (e.g., `part_id`, `supplier_id`)
- Mark as primary key in `primaryKeys` array
- Ensure it's mapped in `primaryKeyMapping` if using datasources

### 3. Display Metadata

- Always provide `displayName` and `pluralDisplayName`
- Use clear, human-readable descriptions
- Choose appropriate icons and colors

### 4. Search Configuration

- Set `indexedForSearch: true` for searchable fields
- Use `SELECTABLE` for filter fields
- Use `SORTABLE` for sortable fields

### 5. Status

- Use `"experimental"` during development
- Switch to `"editable"` for production

---

## Next Steps

1. **Read the example**: Check `supply_chain_example.json`
2. **Use the generator**: See `ontology_generator.py` to build ontologies programmatically
3. **Validate**: Use `ontology_validator.py` to check your JSON
4. **Copy templates**: See `TEMPLATES.md` for copy-paste snippets

---

## Reference

- [Palantir Foundry Docs](https://www.palantir.com/docs/foundry/)
- [Ontology SDK Reference](https://www.palantir.com/docs/foundry/ontology/)
- Generated from analysis of real Palantir ontology files
