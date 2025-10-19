# Palantir Ontology & Foundry Tools

## Repository Purpose

This repository provides comprehensive tools for working with Palantir Foundry ontologies and datasets:

1. **Foundry Dataset Discovery** (NEW)
   - Discover datasets in Foundry folders
   - Analyze schemas and infer foreign key relationships
   - Auto-generate ontologies from existing Foundry data

2. **Ontology Editing & Management**
   - Create ontologies from scratch
   - Edit existing ontologies transactionally
   - Validate ontology structure and types

3. **Foreign Key Inference**
   - Intelligent relationship detection using multiple heuristics
   - Confidence-based recommendations
   - Support for RID patterns, naming conventions, and table name matching

---

## Key Capabilities

### 1. Foundry Dataset Discovery → Ontology Generation

**Primary workflow:** Point at a Foundry folder and automatically generate a complete ontology.

**Tools:**
- `foundry_dataset_cli.py` - Main CLI for Foundry operations
- `foreign_key_analyzer.py` - Relationship inference engine

**Typical usage:**
```bash
# Configure authentication
foundry-cli configure

# Discover all datasets in a folder
foundry-cli discover ri.foundry.main.folder.abc123...

# Infer foreign key relationships
foundry-cli infer-relationships ri.foundry.main.folder.abc123... -o relationships.json

# Generate complete ontology
foundry-cli generate-ontology ri.foundry.main.folder.abc123... "My Ontology" -o ontology.json

# Validate the result
python3 ontology_validator.py ontology.json
```

**What it does:**
- Lists all datasets in the folder
- Fetches schema for each dataset (columns, types, nullability)
- Maps Foundry types → Palantir base types (STRING, INTEGER, LONG, DOUBLE, etc.)
- Infers foreign key relationships using 3 strategies:
  1. **RID Pattern** (VERY_HIGH confidence): Detects `supplier_rid`, `dataset_rid` columns
  2. **Naming Suffix** (HIGH confidence): Detects `customer_id`, `part_key` columns
  3. **Table Name Match** (MEDIUM confidence): Column named `supplier` → Supplier table
- Generates object types with backing dataset RIDs
- Auto-maps properties to dataset columns
- Creates relationships for HIGH/VERY_HIGH confidence inferences
- Exports complete, valid ontology JSON

---

### 2. Ontology Editing (Transactional)

**Tools:**
- `ontology_cli.py` - Transactional CLI for editing ontologies
- `ontology_editor.py` - Programmatic editing interface
- `transaction_manager.py` - Transaction state management

**Typical usage:**
```bash
# Start transaction
python3 ontology_cli.py begin my_ontology.json

# Add object type (shortcode auto-detected)
python3 ontology_cli.py add-object-type Product --primary-key product_id \
  --backing-dataset-rid "ri.foundry.main.dataset.abc123..."

# Add properties (auto-mapped to columns)
python3 ontology_cli.py add-property Product product_id STRING --searchable
python3 ontology_cli.py add-property Product price DOUBLE --sortable

# Add relationships
python3 ontology_cli.py add-relationship Supplier Product supplier_products

# Commit changes
python3 ontology_cli.py commit
```

**Features:**
- ✅ Transaction locking (one transaction at a time)
- ✅ Commit/rollback support
- ✅ Automatic shortcode detection and reuse
- ✅ Backing dataset support (objectSetRid)
- ✅ Auto property-to-column mapping
- ✅ Real UUID generation
- ✅ Built-in validation

---

### 3. Ontology Generation from Scratch

**Tools:**
- `ontology_generator.py` - Programmatic ontology builder

**Typical usage:**
```python
from ontology_generator import OntologyBuilder

# Create builder
builder = OntologyBuilder("Supply Chain")

# Add object type
supplier = builder.add_object_type("Supplier", "supply.supplier", "supplier_id")
supplier.add_string_property("supplier_id", "Supplier ID", searchable=True)
supplier.add_string_property("name", "Name", searchable=True)
supplier.add_double_property("rating", "Rating", sortable=True)

# Add relationships
builder.add_relationship("supplier_parts", "Supplier", "Part")

# Export
builder.export("ontology.json")
```

**Supports all 13 base types:**
STRING, INTEGER, LONG, DOUBLE, FLOAT, BOOLEAN, DATE, TIMESTAMP, TIME_DEPENDENT, GEOPOINT, GEOHASH, GEOSHAPE, ARRAY

---

### 4. Validation

**Tools:**
- `ontology_validator.py` - Comprehensive validation

**Typical usage:**
```bash
python3 ontology_validator.py my_ontology.json
```

**Validates:**
- Required fields and structure
- RID format and uniqueness
- All 13 base types
- Relationship references
- Naming conventions
- Duplicate detection

**Track record:**
- ✅ 0 errors on real Palantir exports (cre8tivemessOntology.json)
- ⚠️ 33 warnings (legitimate naming issues only)

---

## Intelligent Foreign Key Inference

### How It Works

The `foreign_key_analyzer.py` engine uses 3 complementary strategies:

#### Strategy 1: RID Pattern Matching (VERY_HIGH Confidence)

Detects columns that store Foundry RID values.

**Example:**
```
Column: supplier_rid (type: STRING, name contains "rid")
→ Infers relationship to "Suppliers" dataset
→ Confidence: VERY_HIGH (90%+)
→ Strategy: rid_pattern
```

**Detection logic:**
1. Column type suggests RID: `string`, `resource`
2. Column name contains: `rid`, `_ref`, `_resource_id`
3. Extract object type by removing suffix
4. Match to dataset name (exact or singular/plural)

---

#### Strategy 2: Naming Convention with Suffix (HIGH Confidence)

Analyzes common foreign key naming patterns.

**Recognized suffixes:** `_id`, `_rid`, `_key`, `_fk`, `_ref`

**Examples:**
```
customer_id     → Customers table    (HIGH: 70-90%)
part_id         → Parts table        (HIGH: 70-90%)
warehouse_key   → Warehouses table   (HIGH: 70-90%)
```

**Detection logic:**
1. Match column name against suffix patterns
2. Extract base name (e.g., `customer` from `customer_id`)
3. Normalize and look up in dataset names
4. Try exact, plural/singular, PascalCase variations

---

#### Strategy 3: Table Name Match (MEDIUM Confidence)

Detects columns whose names match table names.

**Examples:**
```
Column "supplier" in Parts → Supplier table    (MEDIUM: 50-70%)
Column "warehouse" in Orders → Warehouses      (MEDIUM: 50-70%)
```

**Detection logic:**
1. Normalize column name
2. Check against all dataset names
3. Avoid self-references

---

### Confidence Levels

| Level | Range | When to Use |
|-------|-------|-------------|
| VERY_HIGH | 90%+ | Auto-include in ontology |
| HIGH | 70-90% | Auto-include in ontology |
| MEDIUM | 50-70% | Review before including |
| LOW | 30-50% | Manual review required |
| VERY_LOW | <30% | Manual review required |

**Default behavior:**
- `generate-ontology` includes only HIGH and VERY_HIGH
- `infer-relationships` reports all levels for review

---

## Complete Workflow: Foundry → Ontology

### Use Case: Bootstrapping an Ontology from Existing Data

You have a Foundry folder with 20 datasets representing a supply chain system. You want to create an ontology without manually transcribing schemas and relationships.

**Step 1: Configure**
```bash
foundry-cli configure --hostname mycompany.palantirfoundry.com --token <token>
```

**Step 2: Discover Datasets**
```bash
foundry-cli discover ri.foundry.main.folder.supply_chain... -o datasets.json
```

Output:
```
Found 20 dataset(s):
  • Suppliers (ri.foundry.main.dataset.aaa...)
  • Parts (ri.foundry.main.dataset.bbb...)
  • Orders (ri.foundry.main.dataset.ccc...)
  ... (17 more)
```

**Step 3: Review Relationships**
```bash
foundry-cli infer-relationships ri.foundry.main.folder.supply_chain... -o relationships.json
```

Output:
```
VERY HIGH CONFIDENCE (8 relationships)
  Orders.supplier_rid → Suppliers (RID pattern)
  Parts.manufacturer_rid → Manufacturers (RID pattern)

HIGH CONFIDENCE (12 relationships)
  Orders.customer_id → Customers (naming_suffix)
  OrderItems.part_id → Parts (naming_suffix)

MEDIUM CONFIDENCE (5 relationships)
  Shipments.warehouse → Warehouses (table_name_match)
```

**Step 4: Generate Ontology**
```bash
foundry-cli generate-ontology ri.foundry.main.folder.supply_chain... "Supply Chain" -o supply_chain_ontology.json
```

Output:
```
✓ Found 20 datasets
✓ Loaded 20 schemas
✓ Inferred 25 relationships
✓ Created 20 object types
✓ Added 20 relationships (HIGH/VERY_HIGH only)
✓ Ontology saved to supply_chain_ontology.json
```

**Step 5: Validate**
```bash
python3 ontology_validator.py supply_chain_ontology.json
```

Output:
```
✓ 0 errors
⚠ 15 warnings (naming conventions)
```

**Step 6: Refine (Optional)**
```bash
# Add custom action types not inferred from data
python3 ontology_cli.py begin supply_chain_ontology.json
python3 ontology_cli.py add-action-type CreateOrder
python3 ontology_cli.py add-action-type ShipOrder
python3 ontology_cli.py commit
```

**Result:** Complete, validated ontology with 20 object types, 150+ properties, and 20 relationships—created in minutes instead of hours/days.

---

## File Structure

```
.
├── foundry_dataset_cli.py      # Foundry dataset discovery CLI
├── foreign_key_analyzer.py     # Relationship inference engine
├── foundry_llms.txt            # Foundry tool usage guide
├── ontology_cli.py             # Transactional ontology editing CLI
├── ontology_editor.py          # Programmatic ontology editor
├── ontology_generator.py       # Ontology builder for new ontologies
├── ontology_validator.py       # Validation tool
├── transaction_manager.py      # Transaction state management
├── llms.txt                    # Ontology CLI usage guide
├── ONTOLOGY_GUIDE.md           # Complete ontology reference
├── TEMPLATES.md                # JSON templates
├── FINDINGS.md                 # Type discovery analysis
├── README.md                   # Repository overview
└── archive/                    # Old tools and examples
    ├── cre8tivemessOntology.json  # Real Palantir export (reference)
    ├── supply_chain_example.json  # Example ontology
    └── ... (old experiments)
```

---

## Important Concepts

### Shortcode Auto-Detection

When editing existing ontologies, the CLI automatically detects the shortcode prefix.

**Example:**
```bash
# Ontology has object type: r7hnpvar.supplier
# CLI detects shortcode: r7hnpvar

python3 ontology_cli.py add-object-type Product --primary-key product_id
# Creates: r7hnpvar.product (reuses shortcode)
```

### Backing Dataset Integration

Object types can link to Foundry datasets via `objectSetRid`.

**CLI:**
```bash
python3 ontology_cli.py add-object-type Product --primary-key product_id \
  --backing-dataset-rid "ri.foundry.main.dataset.abc123..."
```

**Result:**
```json
{
  "id": "r7hnpvar.product",
  "datasources": [{
    "version": "v1",
    "backingResourceRid": "ri.foundry.main.dataset.abc123...",
    "datasourceRid": "ri.ontology.main.datasource.xyz789...",
    "type": "dataset"
  }]
}
```

### Property-to-Column Mapping

Properties automatically map to dataset columns when backing dataset exists.

**CLI:**
```bash
# Auto-maps to column "product_id"
python3 ontology_cli.py add-property Product product_id STRING --searchable

# Maps to custom column "ProductName"
python3 ontology_cli.py add-property Product name STRING \
  --column-name "ProductName" --searchable
```

**Result:**
```json
{
  "id": "product_id",
  "baseType": "STRING",
  "source": {
    "columnName": "product_id",
    "datasourceBackingResourceRid": "ri.foundry.main.dataset.abc123...",
    "type": "datasourceColumn"
  }
}
```

---

## LLM Assistant Guidelines

When assisting users with this repository:

### 1. Understanding User Intent

**If user says:** "I want to create an ontology from Foundry datasets"
**→ Use:** `foundry_dataset_cli.py` workflow

**If user says:** "I want to add objects/properties to an existing ontology"
**→ Use:** `ontology_cli.py` workflow

**If user says:** "I want to build an ontology from scratch"
**→ Use:** `ontology_generator.py` approach

### 2. Recommending Workflows

**For new ontologies from existing data:**
```bash
foundry-cli generate-ontology <folder_rid> "Name" -o ontology.json
```

**For editing existing ontologies:**
```bash
python3 ontology_cli.py begin ontology.json
# ... make changes
python3 ontology_cli.py commit
```

**For adding Foundry datasets to existing ontology:**
```bash
foundry-cli update-ontology <folder_rid> existing_ontology.json
```

### 3. Key Questions to Ask

Before recommending a tool, clarify:

1. **Do you have existing Foundry datasets?**
   - Yes → Use `foundry_dataset_cli.py`
   - No → Use `ontology_generator.py`

2. **Do you have an existing ontology file?**
   - Yes → Use `ontology_cli.py` or `update-ontology`
   - No → Use `generate-ontology` or `ontology_generator.py`

3. **Do you want to review relationships before committing?**
   - Yes → Use `infer-relationships` first
   - No → Use `generate-ontology` directly

### 4. Common User Mistakes to Prevent

❌ **Manually editing JSON files**
→ Always use `ontology_cli.py` for edits (transactional, validated)

❌ **Forgetting to commit transactions**
→ Remind: `python3 ontology_cli.py commit`

❌ **Including all inferred relationships blindly**
→ Recommend reviewing `infer-relationships` output first

❌ **Not validating after generation**
→ Always validate: `python3 ontology_validator.py ontology.json`

### 5. Debugging Assistance

**If validation fails:**
1. Check for missing required fields
2. Verify RID formats (ri.{service}.main.{type}.{uuid})
3. Ensure base types are valid (one of 13 types)
4. Check relationship references exist

**If relationships not detected:**
1. Review column naming conventions
2. Check if datasets follow foreign key patterns
3. Manually add with `ontology_cli.py add-relationship`

**If authentication fails:**
1. Verify hostname format (no https://, no trailing /)
2. Check token validity
3. Reconfigure: `foundry-cli configure`

---

## Quick Reference Commands

### Foundry Discovery
```bash
foundry-cli configure                                   # Setup auth
foundry-cli discover <folder_rid>                       # List datasets
foundry-cli analyze <dataset_rid>                       # Schema analysis
foundry-cli infer-relationships <folder_rid>            # Detect foreign keys
foundry-cli generate-ontology <folder_rid> "Name" -o x.json   # Generate ontology
foundry-cli update-ontology <folder_rid> ontology.json  # Update existing
```

### Ontology Editing
```bash
python3 ontology_cli.py begin ontology.json             # Start transaction
python3 ontology_cli.py add-object-type Name --primary-key id   # Add object
python3 ontology_cli.py add-property Object prop TYPE   # Add property
python3 ontology_cli.py add-relationship One Many rel   # Add relationship
python3 ontology_cli.py commit                          # Commit changes
python3 ontology_cli.py rollback                        # Discard changes
```

### Validation
```bash
python3 ontology_validator.py ontology.json             # Validate ontology
```

---

## Documentation Hierarchy

1. **Start here:** `README.md` - Repository overview
2. **Foundry tools:** `foundry_llms.txt` - Complete Foundry CLI guide
3. **Ontology editing:** `llms.txt` - Complete ontology CLI guide
4. **Reference:** `ONTOLOGY_GUIDE.md` - Detailed ontology concepts
5. **Templates:** `TEMPLATES.md` - Copy-paste JSON snippets
6. **Analysis:** `FINDINGS.md` - Type discovery from real exports

---

## Success Metrics

This toolkit has been validated against real Palantir exports:

✅ **0 validation errors** on real Palantir ontology (cre8tivemessOntology.json)
✅ **13 base types** supported (originally 6, discovered 7 more from analysis)
✅ **3 inference strategies** for foreign keys
✅ **5 confidence levels** for relationship recommendations
✅ **Transactional editing** with commit/rollback
✅ **Automatic shortcode detection** and reuse
✅ **Full backing dataset support** with column mapping

---

## Contributing & Extending

### Adding New Inference Strategies

Edit `foreign_key_analyzer.py`:

```python
def _infer_from_custom_strategy(self, source_ds, column, all_datasets):
    """Custom inference logic"""
    relationships = []

    # Your logic here
    if some_condition:
        relationships.append(InferredRelationship(
            source_dataset=source_ds.name,
            source_column=column.name,
            target_dataset=target_name,
            confidence=ConfidenceLevel.HIGH,
            inference_strategy='custom_strategy'
        ))

    return relationships
```

### Adding New Foundry Type Mappings

Edit `foundry_dataset_cli.py`:

```python
FOUNDRY_TO_PALANTIR_TYPE_MAP = {
    "STRING": "STRING",
    "CUSTOM_FOUNDRY_TYPE": "STRING",  # Add mapping
    # ... existing mappings
}
```

---

## Common Use Cases

### 1. Bootstrapping from Scratch
No ontology, have Foundry data → Use `generate-ontology`

### 2. Adding New Datasets
Have ontology, have new Foundry data → Use `update-ontology`

### 3. Manual Refinement
Have ontology, need custom changes → Use `ontology_cli.py`

### 4. Creating Test Ontologies
No Foundry data, need example → Use `ontology_generator.py`

### 5. Validating Exports
Have ontology from elsewhere → Use `ontology_validator.py`

---

## Summary

This repository provides a complete toolkit for Palantir Foundry ontology management:

🔍 **Discover** datasets in Foundry folders
🧠 **Infer** foreign key relationships intelligently
🏗️ **Generate** complete ontologies automatically
✏️ **Edit** ontologies transactionally with CLI
✅ **Validate** against real Palantir standards
🔗 **Integrate** with backing datasets and column mappings

**Primary value:** Eliminate manual ontology creation by bootstrapping from existing Foundry data structures.
