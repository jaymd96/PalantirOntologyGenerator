# Palantir Ontology & Foundry Tools

A comprehensive toolkit for discovering Foundry datasets, inferring relationships, and creating/editing Palantir Foundry ontology JSON files with full transactional support.

## 🎯 Core Tools

### NEW: `foundry_agent.py` - Interactive CSV Upload & Ontology Sync ⭐⭐⭐
**Upload CSVs to Foundry and automatically sync ontologies**

Conversational agent that discovers CSVs, uploads them as Foundry datasets, and automatically updates ontologies with inferred schemas and relationships.

```bash
# Configure authentication (one-time)
foundry-cli configure --hostname mycompany.palantirfoundry.com --token <token>

# Interactive mode - upload CSVs and sync ontology
pixi run agent --csv-dir ./my-data --ontology my_ontology.json

# Automatic mode (no prompts)
pixi run agent --csv-dir ./data --ontology my_ontology.json \
               --parent-folder ri.foundry.main.folder.abc... --auto

# Analyze CSVs without uploading
pixi run agent --csv-dir ./data --analyze-only

# View state summary
pixi run agent --summary

# Get full guide
cat agent_guide.txt
```

**Features:**
- ✅ Discovers and analyzes CSV files
- ✅ Auto-infers column types (CSV → Foundry types)
- ✅ Detects primary keys and foreign key relationships
- ✅ Creates Foundry folder/project structure
- ✅ Uploads CSV files as datasets with transactions
- ✅ Auto-syncs ontology with new datasets
- ✅ Generates object types and properties from schemas
- ✅ Infers and adds relationships automatically
- ✅ Persists RIDs across sessions (.foundry-state.json)
- ✅ Search and navigation (find by path, list folders, etc.)
- ✅ Incremental uploads (skips already uploaded files)
- ✅ Interactive and automatic modes

**Workflow:**
1. Discovers CSVs in directory
2. Analyzes schemas and infers types
3. Creates/finds target Foundry folder
4. Uploads datasets with progress tracking
5. Auto-generates ontology objects and properties
6. Infers and adds relationships
7. Saves state for future sessions

---

### `foundry_dataset_cli.py` - Foundry Dataset Discovery ⭐⭐
**Bootstrap ontologies from existing Foundry data**

Automatically discover datasets, analyze schemas, infer foreign keys, and generate complete ontologies from Foundry folders.

```bash
# Configure authentication
foundry-cli configure --hostname mycompany.palantirfoundry.com --token <token>

# Discover datasets in a folder
foundry-cli discover ri.foundry.main.folder.abc123...

# Infer foreign key relationships
foundry-cli infer-relationships ri.foundry.main.folder.abc123... -o relationships.json

# Generate complete ontology automatically
foundry-cli generate-ontology ri.foundry.main.folder.abc123... "Supply Chain" -o ontology.json

# Add datasets to existing ontology
foundry-cli update-ontology ri.foundry.main.folder.abc123... existing_ontology.json

# Get full guide
foundry-cli --llm-txt-guide
```

**Features:**
- ✅ Automatic dataset discovery in Foundry folders
- ✅ Schema analysis with type mapping (Foundry → Palantir types)
- ✅ Intelligent foreign key inference (3 strategies, 5 confidence levels)
- ✅ Auto-generate complete ontologies from datasets
- ✅ Transactional updates to existing ontologies
- ✅ Backing dataset support (objectSetRid)
- ✅ Auto property-to-column mapping
- ✅ Real UUID generation

**Foreign Key Inference Strategies:**
1. **RID Pattern** (VERY_HIGH confidence): Detects `supplier_rid`, `dataset_rid` columns
2. **Naming Suffix** (HIGH confidence): Detects `customer_id`, `part_key`, `warehouse_fk`
3. **Table Name Match** (MEDIUM confidence): Column named `supplier` → Supplier table

---

### `foundry_describe_cli.py` - LLM-Powered Description Generator ⭐
**Automatically generate dataset and column descriptions using Claude**

Uses Claude to analyze dataset schemas and generate meaningful descriptions for datasets and columns.

```bash
# Set up Claude API key
export ANTHROPIC_API_KEY="sk-ant-..."

# Generate descriptions for a single dataset
foundry-describe describe-dataset ri.foundry.main.dataset.abc123... -o descriptions.json

# Generate descriptions for all datasets in a folder
foundry-describe describe-folder ri.foundry.main.folder.abc123... -o folder_descriptions.json

# Add domain context for better descriptions
foundry-describe describe-folder ri.foundry.main.folder.abc123... \
  --context "Supply chain data for automotive parts manufacturing"

# Preview changes (dry-run)
foundry-describe apply descriptions.json --dry-run

# Apply descriptions to Foundry (requires foundry_sdk)
foundry-describe apply descriptions.json
```

**Features:**
- ✅ LLM-powered description generation using Claude
- ✅ Analyzes column names, types, and sample data
- ✅ Generates dataset-level descriptions
- ✅ Generates column-level descriptions
- ✅ Auto-detects PII and data categories
- ✅ Domain context support for better accuracy
- ✅ Batch processing of entire folders
- ✅ Dry-run mode for review before applying
- ✅ Saves descriptions to JSON for review/editing
- ✅ Applies descriptions to Foundry via SDK

**Generated metadata:**
- `description`: Human-readable description
- `pii`: "true"/"false" for PII detection
- `data_category`: identifier, contact_info, financial, temporal, measurement, categorical, other

---

### `ontology_cli.py` - Transactional CLI ⭐
**Main tool for editing existing ontologies**

Transactional command-line interface with commit/rollback support, automatic shortcode detection, and full backing dataset support.

```bash
# Start editing
python3 ontology_cli.py begin my_ontology.json

# Add object type (auto-detects shortcode)
python3 ontology_cli.py add-object-type Product --primary-key product_id \
  --backing-dataset-rid "ri.foundry.main.dataset.{uuid}"

# Add properties (auto-maps to dataset columns)
python3 ontology_cli.py add-property Product product_id STRING --searchable
python3 ontology_cli.py add-property Product name STRING \
  --column-name "ProductName" --searchable

# Commit changes
python3 ontology_cli.py commit

# Get full guide
python3 ontology_cli.py --llm-txt-guide
```

**Features:**
- ✅ Transaction locking (one transaction at a time)
- ✅ Commit/rollback support
- ✅ Automatic shortcode detection and reuse
- ✅ Backing dataset support (objectSetRid)
- ✅ Auto property-to-column mapping
- ✅ Real UUID generation
- ✅ Built-in validation
- ✅ Change tracking and status

---

### `ontology_generator.py` - Programmatic Builder
**For creating ontologies from scratch in Python**

```python
from ontology_generator import OntologyBuilder

# Create builder
builder = OntologyBuilder("My Supply Chain")

# Add object type
part = builder.add_object_type("Part", "mycompany.part", primary_key="part_id")
part.add_string_property("part_id", "Part ID", searchable=True)
part.add_double_property("unit_cost", "Unit Cost", sortable=True)
part.add_long_property("serial_number", "Serial Number")

# Add relationship
builder.add_relationship("supplier_parts", "Supplier", "Part")

# Export
builder.export("my_ontology.json")
```

**Supports all 13 base types:**
- STRING, INTEGER, LONG, DOUBLE, FLOAT
- BOOLEAN, DATE, TIMESTAMP, TIME_DEPENDENT
- GEOPOINT, GEOHASH, GEOSHAPE, ARRAY

---

### `ontology_validator.py` - Validation Tool
**Validate ontology JSON files**

```bash
python3 ontology_validator.py my_ontology.json
```

**Validates:**
- ✅ Required fields and structure
- ✅ RID format and uniqueness
- ✅ Naming conventions
- ✅ All 13 base types
- ✅ Relationship references
- ✅ Duplicate detection

---

## 📚 Documentation

### `foundry_llms.txt` - Foundry Tool LLM Usage Guide (NEW)
Comprehensive guide for Foundry dataset discovery with:
- Complete command reference (discover, analyze, infer-relationships, generate-ontology)
- Authentication setup
- Type mapping reference (Foundry → Palantir)
- Foreign key inference strategies explained
- Confidence levels and when to use them
- Integration with ontology tools
- Common workflows
- Best practices

### `llms.txt` - Ontology CLI LLM Usage Guide
Comprehensive guide with:
- Full command reference
- All 13 base types explained
- JSON schema documentation
- Property-to-column mapping guide
- Common workflows
- Transaction best practices

### `.claude/CLAUDE_PROJECT.md` - Repository Guide for LLMs (NEW)
Complete repository overview for Claude and other LLMs:
- Repository purpose and capabilities
- Tool selection guidelines
- Complete workflow examples
- Common use cases
- Debugging assistance
- Quick reference commands

### `ONTOLOGY_GUIDE.md` - Detailed Documentation
Complete reference guide covering:
- Ontology structure
- All 13 base types with usage guidelines
- Object types, properties, relationships
- Action types and type groups
- Best practices

### `TEMPLATES.md` - Copy-Paste Templates
Ready-to-use JSON templates for:
- All 13 property types
- Object types
- Relationships
- Action types
- Complete examples

### `FINDINGS.md` - Analysis & Discoveries
Documents the 7 additional base types discovered from real Palantir exports:
- LONG, FLOAT, DATE
- TIME_DEPENDENT, GEOHASH, GEOSHAPE, ARRAY

---

## 🚀 Quick Start

### 0. See It In Action

**📺 [View Complete Example Session with Annotations](EXAMPLE_SESSION.md)**

Step-by-step terminal session showing:
- CSV upload workflow
- Interactive prompts and responses
- Under-the-hood annotations (API calls, state changes)
- State file contents
- Ontology structure
- Incremental updates

### 1. Edit Existing Ontology (Recommended)

```bash
# Start transaction
python3 ontology_cli.py begin my_ontology.json

# Add entities
python3 ontology_cli.py add-object-type Warehouse --primary-key warehouse_id
python3 ontology_cli.py add-property Warehouse warehouse_id STRING --searchable
python3 ontology_cli.py add-property Warehouse location GEOPOINT

# Commit
python3 ontology_cli.py commit
```

### 2. Create New Ontology from Scratch

```python
from ontology_generator import OntologyBuilder

builder = OntologyBuilder("My Ontology")
# ... add object types, properties, relationships
builder.export("new_ontology.json")
```

### 3. Validate Ontology

```bash
python3 ontology_validator.py my_ontology.json
```

---

## 🎨 Key Features

### Automatic Shortcode Detection
The CLI detects and reuses your ontology's shortcode (like `r7hnpvar`):
```bash
ontology-cli add-object-type Product --primary-key product_id
# ℹ Detected ontology shortcode: r7hnpvar
# ✓ Added object type 'Product'
#   ID: r7hnpvar.product  ← Uses detected shortcode!
```

### Backing Dataset Support
Link object types to Foundry datasets:
```bash
ontology-cli add-object-type Product --primary-key product_id \
  --backing-dataset-rid "ri.foundry.main.dataset.{uuid}"
```

Creates datasource with auto-generated RID.

### Property-to-Column Mapping
Properties automatically map to dataset columns:
```bash
# Auto-maps to column "product_id"
ontology-cli add-property Product product_id STRING --searchable

# Maps to custom column "ProductName"
ontology-cli add-property Product name STRING \
  --column-name "ProductName" --searchable
```

Creates proper `source` field with `datasourceColumn` type.

---

## 📁 Repository Structure

```
.
├── foundry_agent.py         # Interactive CSV upload & ontology sync (NEW)
├── foundry_uploader.py      # Foundry SDK wrapper with search/navigation (NEW)
├── foundry_state_manager.py # RID persistence & session state (NEW)
├── csv_schema_analyzer.py   # CSV type inference & schema analysis (NEW)
├── ontology_sync.py         # Automatic ontology synchronization (NEW)
├── foundry_dataset_cli.py   # Foundry dataset discovery CLI
├── foundry_describe_cli.py  # LLM-powered description generator
├── foundry_schema_updater.py # Schema update integration
├── foreign_key_analyzer.py  # Foreign key inference engine
├── ontology_cli.py          # Transactional CLI (main tool)
├── ontology_editor.py       # Editor class for modifying ontologies
├── ontology_generator.py    # Generator for creating ontologies
├── ontology_validator.py    # Validation tool
├── transaction_manager.py   # Transaction state management
├── agent_guide.txt          # Foundry agent usage guide (NEW)
├── foundry_llms.txt         # Foundry tool LLM usage guide
├── llms.txt                 # Ontology CLI LLM usage guide
├── pixi.toml                # Pixi configuration (NEW)
├── requirements.txt         # Python dependencies
├── ONTOLOGY_GUIDE.md        # Complete reference
├── TEMPLATES.md             # Copy-paste templates
├── FINDINGS.md              # Type discovery analysis
├── .claude/
│   └── CLAUDE_PROJECT.md    # Repository guide for LLMs
└── archive/                 # Old tools and examples
    ├── condense_schema.py
    ├── reverse_json_schema.py
    ├── optimize_schema.py
    ├── cre8tivemessOntology.json  # Real Palantir export
    ├── supply_chain_example.json  # Example ontology
    └── ... (old experiments)
```

---

## 🔧 Supporting Modules

### `foundry_uploader.py` (NEW)
Foundry Platform SDK wrapper:
- Create folders, projects, and datasets
- Upload CSV files with transaction management
- Search and navigation (get by path, list folders, recursive search)
- Integrates with FoundryStateManager for RID persistence
- Schema application and validation

### `foundry_state_manager.py` (NEW)
Session state and RID persistence:
- Tracks datasets, folders, projects in `.foundry-state.json`
- CSV-to-dataset mappings
- Upload history with timestamps
- Ontology sync status
- State import/export

### `csv_schema_analyzer.py` (NEW)
CSV analysis and type inference:
- Auto-detects column types (CSV → Foundry types)
- Infers primary keys with confidence scoring
- Detects foreign key relationships
- Generates ontology property definitions
- Sample value extraction

### `ontology_sync.py` (NEW)
Automatic ontology synchronization:
- Syncs datasets to ontology files
- Auto-generates object types from CSVs
- Adds properties with column mappings
- Infers and adds relationships
- Transactional updates with rollback

### `foreign_key_analyzer.py`
Intelligent foreign key inference engine:
- Multi-strategy relationship detection (RID pattern, naming conventions, table matching)
- Confidence-based scoring (VERY_HIGH to VERY_LOW)
- Deduplication with confidence ranking
- Human-readable relationship reports
- Dataset normalization (singular/plural, PascalCase, snake_case)

### `foundry_schema_updater.py`
Foundry SDK integration for schema updates:
- Apply descriptions to dataset columns
- Update custom metadata (PII, data categories)
- Rename columns
- Compatible with foundry_sdk library
- Batch update support

### `transaction_manager.py`
Handles transaction state:
- Lock file management
- Staging area (`.ontology-transaction/`)
- Commit/rollback operations
- Change logging

### `ontology_editor.py`
High-level editing operations:
- Add object types with shortcode detection
- Add properties with column mapping
- Add relationships
- Add action types

---

## 📦 Archive Folder

The `archive/` folder contains:
- **Old tools**: Previous schema analysis and optimization tools
- **Examples**: Sample ontology files (including real Palantir export)
- **Experiments**: Test files and optimization results
- **Old docs**: Previous documentation versions

**Archived tools:**
- `condense_schema.py` - Schema condensation
- `reverse_json_schema.py` - Reverse engineering
- `optimize_schema.py` - Schema optimization
- `generate_faker.py` - Fake data generation
- And more...

**Archived examples:**
- `cre8tivemessOntology.json` - Real Palantir export (important reference)
- `supply_chain_example.json` - Example we created
- Various test and optimization result files

---

## 🎓 Usage Examples

### NEW: Complete Workflow: Foundry Discovery → Ontology

Bootstrap a complete ontology from existing Foundry datasets:

```bash
# 1. Configure authentication (one-time)
foundry-cli configure --hostname mycompany.palantirfoundry.com --token <your-token>

# 2. Discover all datasets in folder
foundry-cli discover ri.foundry.main.folder.abc123... -o datasets.json
# Output: Found 15 datasets

# 3. Review inferred relationships
foundry-cli infer-relationships ri.foundry.main.folder.abc123... -o relationships.json
# Output:
#   VERY HIGH CONFIDENCE (5 relationships)
#   HIGH CONFIDENCE (8 relationships)
#   MEDIUM CONFIDENCE (3 relationships)

# 4. Generate complete ontology (includes HIGH/VERY_HIGH relationships only)
foundry-cli generate-ontology ri.foundry.main.folder.abc123... "Supply Chain" -o ontology.json
# Auto-creates:
#   - 15 object types (one per dataset)
#   - 150+ properties (all columns, auto-typed)
#   - 13 relationships (HIGH/VERY_HIGH confidence)
#   - Backing dataset RIDs (objectSetRid)
#   - Column mappings for all properties

# 5. Validate
python3 ontology_validator.py ontology.json
# Output: ✓ 0 errors

# 6. Refine with CLI (add custom elements)
python3 ontology_cli.py begin ontology.json
python3 ontology_cli.py add-action-type CreateOrder
python3 ontology_cli.py add-action-type ShipOrder
python3 ontology_cli.py commit
```

**Result:** Complete, validated ontology created in minutes instead of hours.

---

### NEW: Complete Workflow: Add LLM-Generated Descriptions

Enhance your datasets with meaningful, AI-generated descriptions:

```bash
# 1. Set up Claude API key
export ANTHROPIC_API_KEY="sk-ant-..."

# 2. Generate descriptions for all datasets in a folder
foundry-describe describe-folder ri.foundry.main.folder.abc123... \
  --context "Supply chain management system tracking parts, suppliers, and orders" \
  -o descriptions.json

# Output:
#   Processing dataset 1/15: Suppliers
#   ✓ Generated descriptions for Suppliers
#   Processing dataset 2/15: Parts
#   ✓ Generated descriptions for Parts
#   ...
#   ✓ All descriptions saved to: descriptions.json

# 3. Review generated descriptions
cat descriptions.json | jq '.datasets[0]'
# {
#   "dataset_name": "Suppliers",
#   "dataset_description": "Contains supplier information including contact details, locations, and business metadata",
#   "column_descriptions": {
#     "supplier_id": "Unique identifier for each supplier",
#     "company_name": "Legal name of the supplier company",
#     "email": "Primary contact email address for supplier communications",
#     ...
#   },
#   "custom_metadata": {
#     "email": {
#       "pii": "true",
#       "data_category": "contact_info"
#     },
#     "supplier_id": {
#       "pii": "false",
#       "data_category": "identifier"
#     }
#   }
# }

# 4. Preview changes (dry-run)
foundry-describe apply descriptions.json --dry-run

# 5. Apply to Foundry (requires: pip install foundry-platform-sdk)
foundry-describe apply descriptions.json

# Result: All datasets now have:
# - Meaningful dataset descriptions
# - Clear column descriptions
# - PII flagging
# - Data category classification
```

---

### Complete Workflow: Object Type with Dataset

```bash
# Start transaction
ontology-cli begin my_ontology.json

# Create object type with backing dataset
ontology-cli add-object-type Product --primary-key product_id \
  --backing-dataset-rid "ri.foundry.main.dataset.abc123..."
# Auto-generates ID: r7hnpvar.product (using detected shortcode)

# Add properties (auto-mapped to columns)
ontology-cli add-property Product product_id STRING --searchable
ontology-cli add-property Product name STRING --searchable --sortable
ontology-cli add-property Product price DOUBLE --sortable

# Custom column mapping
ontology-cli add-property Product category STRING \
  --column-name "CategoryName" --searchable

# Add relationship
ontology-cli add-relationship Supplier Product supplier_products

# Validate and commit
ontology-cli validate
ontology-cli commit
```

### Programmatic Generation

```python
from ontology_generator import OntologyBuilder

builder = OntologyBuilder("Manufacturing")

# Add Factory object type
factory = builder.add_object_type("Factory", "mfg.factory", "factory_id")
factory.add_string_property("factory_id", "Factory ID", searchable=True)
factory.add_string_property("name", "Name", searchable=True)
factory.add_geopoint_property("location", "Location")
factory.add_long_property("capacity", "Capacity", sortable=True)

# Add Machine object type
machine = builder.add_object_type("Machine", "mfg.machine", "machine_id")
machine.add_string_property("machine_id", "Machine ID", searchable=True)
machine.add_string_property("status", "Status", searchable=True)
machine.add_date_property("last_maintenance", "Last Maintenance", sortable=True)

# Add relationship
builder.add_relationship("factory_machines", "Factory", "Machine")

# Export
builder.export("manufacturing_ontology.json")
```

---

## 🛠️ All Supported Base Types

| Type | Description | Use Cases |
|------|-------------|-----------|
| `STRING` | Text data | Names, descriptions, codes |
| `INTEGER` | 32-bit integer | Counts, small IDs |
| `LONG` | 64-bit integer | Large IDs, timestamps in ms |
| `DOUBLE` | 64-bit float | High-precision decimals |
| `FLOAT` | 32-bit float | Measurements |
| `BOOLEAN` | True/false | Flags, switches |
| `DATE` | Date only | Birth dates, event dates |
| `TIMESTAMP` | Date + time | Created/updated timestamps |
| `TIME_DEPENDENT` | Time-series | Stock prices, sensor data |
| `GEOPOINT` | Lat/long | Single locations |
| `GEOHASH` | Geo hash | Proximity searches |
| `GEOSHAPE` | Shapes | Boundaries, routes |
| `ARRAY` | Array type | Lists/collections |

---

## 📖 Learn More

### CSV Upload & Ontology Sync (NEW)
- Read `agent_guide.txt` for complete Foundry agent guide
- See `foundry_uploader.py` for SDK wrapper implementation
- See `csv_schema_analyzer.py` for type inference engine
- See `ontology_sync.py` for automatic sync logic
- See `foundry_state_manager.py` for RID persistence

### Foundry Dataset Discovery & Description
- Read `foundry_llms.txt` for complete Foundry CLI guide
- Check `.claude/CLAUDE_PROJECT.md` for repository overview and LLM guidelines
- See `foreign_key_analyzer.py` for inference engine implementation
- See `foundry_describe_cli.py` for LLM-powered description generation
- See `foundry_schema_updater.py` for Foundry SDK integration

### Ontology Editing & Management
- Read `llms.txt` for complete ontology CLI guide
- Read `ONTOLOGY_GUIDE.md` for detailed documentation
- Check `TEMPLATES.md` for ready-to-use JSON snippets
- See `FINDINGS.md` for type discovery analysis

---

## 🤝 Contributing

This toolkit was built through analysis of real Palantir Foundry exports and iterative development. The validator successfully handles real-world ontologies with 0 errors.

---

## ✅ Validation Results

**Before updates:**
- ❌ 30 errors (false positives)
- ⚠️ 52 warnings (unknown types)

**After updates:**
- ✅ 0 errors
- ⚠️ 33 warnings (only legitimate naming issues)

**Success rate:** 100% validation of real Palantir exports! 🎉
