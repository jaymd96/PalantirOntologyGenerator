# Foundry Agent - Example Session

This example demonstrates a complete workflow: uploading CSVs to Foundry and auto-syncing an ontology.

## Scenario

You have 3 CSV files for a supply chain system:
- `suppliers.csv` - Supplier information
- `products.csv` - Product catalog
- `orders.csv` - Purchase orders

You want to:
1. Upload them as Foundry datasets
2. Automatically create an ontology with proper relationships

---

## Step 1: Prepare Sample Data

```bash
# Create sample directory
mkdir supply-chain-data
cd supply-chain-data

# Create suppliers.csv
cat > suppliers.csv << 'EOF'
supplier_id,company_name,contact_email,country,rating
SUP001,Acme Manufacturing,contact@acme.com,USA,4.5
SUP002,Global Parts Ltd,info@globalparts.com,UK,4.8
SUP003,TechSupply Co,sales@techsupply.com,Germany,4.2
EOF

# Create products.csv
cat > products.csv << 'EOF'
product_id,product_name,supplier_id,unit_price,stock_quantity,category
PROD001,Widget A,SUP001,12.50,500,Electronics
PROD002,Widget B,SUP001,18.75,300,Electronics
PROD003,Gadget X,SUP002,45.00,150,Hardware
PROD004,Component Z,SUP003,8.25,1000,Components
EOF

# Create orders.csv
cat > orders.csv << 'EOF'
order_id,product_id,supplier_id,quantity,order_date,status
ORD001,PROD001,SUP001,100,2025-01-15,completed
ORD002,PROD003,SUP002,50,2025-01-16,pending
ORD003,PROD004,SUP003,200,2025-01-17,shipped
EOF

cd ..
```

**State:** 3 CSV files created in `./supply-chain-data/`

---

## Step 2: Configure Foundry Authentication

```bash
# Configure Foundry CLI (one-time setup)
foundry-cli configure \
  --hostname mycompany.palantirfoundry.com \
  --token sk-foundry-abc123xyz...

# Output:
# ✓ Configuration saved to ~/.foundry/config.json
```

**State:** Foundry credentials stored, SDK can now authenticate

---

## Step 3: Run Agent in Interactive Mode

```bash
pixi run agent --csv-dir ./supply-chain-data --ontology supply_chain_ontology.json
```

### Terminal Output:

```
🚀 Foundry Agent - Interactive CSV Upload
============================================================

Initializing Foundry client...
✓ Connected to mycompany.palantirfoundry.com

✓ Found 3 CSV files:
  1. orders.csv
  2. products.csv
  3. suppliers.csv

📊 Analyzing 3 CSV files...
============================================================

orders.csv
  Rows: 3
  Columns: 6
  Primary Key: order_id (confidence: 70)
  Foreign Keys: 2 detected

products.csv
  Rows: 4
  Columns: 6
  Primary Key: product_id (confidence: 70)
  Foreign Keys: 1 detected

suppliers.csv
  Rows: 3
  Columns: 5
  Primary Key: supplier_id (confidence: 70)
  Foreign Keys: None detected

============================================================
📁 Target Foundry Structure
============================================================

Enter parent folder RID (or press Enter to create new):
```

**Annotations:**
```
# Under the hood:
# 1. CSVSchemaAnalyzer reads each CSV file
# 2. Infers types: supplier_id → STRING, unit_price → DOUBLE, quantity → LONG
# 3. Detects primary keys by looking for "_id" suffix and uniqueness
# 4. Detects foreign keys:
#    - orders.csv: product_id → Products (HIGH confidence)
#    - orders.csv: supplier_id → Suppliers (HIGH confidence)
#    - products.csv: supplier_id → Suppliers (HIGH confidence)
# 5. No state file exists yet, so no previous uploads found
```

### User Input:

```
Enter parent folder RID (or press Enter to create new): [Press Enter]

Enter new folder name: Supply Chain Data
```

### Terminal Output:

```
📁 Creating folder: Supply Chain Data...
✓ Folder created: Supply Chain Data (RID: ri.foundry.main.folder.d4e5f6a7...)

============================================================
📋 Upload Plan Preview
============================================================

orders
  CSV: orders.csv
  Rows: 3
  Columns: 6
  Primary Key: order_id

products
  CSV: products.csv
  Rows: 4
  Columns: 6
  Primary Key: product_id

suppliers
  CSV: suppliers.csv
  Rows: 3
  Columns: 5
  Primary Key: supplier_id

============================================================
Proceed with upload? [y/N]: y
```

**Annotations:**
```
# Under the hood:
# 1. FoundryUploader.create_folder() calls Foundry SDK:
#    client.filesystem.Folder.create(name="Supply Chain Data")
# 2. API returns new folder RID: ri.foundry.main.folder.d4e5f6a7...
# 3. FoundryStateManager saves to .foundry-state.json:
#    {
#      "folders": {
#        "Supply Chain Data": {
#          "rid": "ri.foundry.main.folder.d4e5f6a7...",
#          "created_at": "2025-01-19T14:30:00"
#        }
#      }
#    }
```

### Terminal Output:

```
============================================================
⬆️  Uploading CSVs to Foundry...
============================================================

[1/3] orders
⬆️  Uploading CSV: orders.csv → orders...
📊 Creating dataset: orders...
✓ Dataset created: orders (RID: ri.foundry.main.dataset.a1b2c3d4...)
  Rows: 3
  Columns: 6
  Uploading to Foundry...
✓ Upload complete: orders.csv

[2/3] products
⬆️  Uploading CSV: products.csv → products...
📊 Creating dataset: products...
✓ Dataset created: products (RID: ri.foundry.main.dataset.e5f6g7h8...)
  Rows: 4
  Columns: 6
  Uploading to Foundry...
✓ Upload complete: products.csv

[3/3] suppliers
⬆️  Uploading CSV: suppliers.csv → suppliers...
📊 Creating dataset: suppliers...
✓ Dataset created: suppliers (RID: ri.foundry.main.dataset.i9j0k1l2...)
  Rows: 3
  Columns: 5
  Uploading to Foundry...
✓ Upload complete: suppliers.csv

============================================================
✓ Batch upload complete:
  Successful: 3
  Failed: 0
```

**Annotations:**
```
# Under the hood for EACH upload:
#
# 1. FoundryUploader.upload_csv() for orders.csv:
#    a) Creates dataset via SDK:
#       client.datasets.Dataset.create(
#         name="orders",
#         parent_folder_rid="ri.foundry.main.folder.d4e5f6a7..."
#       )
#    b) Gets dataset RID: ri.foundry.main.dataset.a1b2c3d4...
#    c) Reads CSV file as binary
#    d) Uploads file via SDK (creates transaction automatically):
#       client.datasets.Dataset.File.upload(
#         dataset_rid="ri.foundry.main.dataset.a1b2c3d4...",
#         file_path="orders.csv",
#         body=<binary content>,
#         branch="master"
#       )
#    e) SDK automatically commits the transaction
#
# 2. FoundryStateManager records in .foundry-state.json:
#    {
#      "datasets": {
#        "orders": {
#          "rid": "ri.foundry.main.dataset.a1b2c3d4...",
#          "csv_file": "./supply-chain-data/orders.csv",
#          "parent_folder_rid": "ri.foundry.main.folder.d4e5f6a7...",
#          "created_at": "2025-01-19T14:31:00"
#        }
#      },
#      "csv_mappings": {
#        "./supply-chain-data/orders.csv": {
#          "dataset_name": "orders",
#          "dataset_rid": "ri.foundry.main.dataset.a1b2c3d4..."
#        }
#      },
#      "upload_history": [
#        {
#          "csv_file": "./supply-chain-data/orders.csv",
#          "dataset_name": "orders",
#          "dataset_rid": "ri.foundry.main.dataset.a1b2c3d4...",
#          "row_count": 3,
#          "status": "success",
#          "timestamp": "2025-01-19T14:31:00"
#        }
#      ]
#    }
#
# 3. Repeat for products.csv and suppliers.csv
```

### Terminal Output Continues:

```
============================================================
🔄 Syncing Ontology...
============================================================

Sync ontology with uploaded datasets? [y/N]: y

🔄 Syncing 3 datasets to ontology
============================================================

🔄 Syncing dataset to ontology: orders
  Analyzing CSV schema...
  Primary key: order_id
  Adding object type: orders
  Adding properties...
  ✓ Added 6 properties

🔄 Syncing dataset to ontology: products
  Analyzing CSV schema...
  Primary key: product_id
  Adding object type: products
  Adding properties...
  ✓ Added 6 properties

🔄 Syncing dataset to ontology: suppliers
  Analyzing CSV schema...
  Primary key: supplier_id
  Adding object type: suppliers
  Adding properties...
  ✓ Added 5 properties

============================================================
🔗 Inferring relationships between datasets...
  ✓ Added: products → suppliers (products_to_suppliers)
  ✓ Added: orders → products (orders_to_products)
  ✓ Added: orders → suppliers (orders_to_suppliers)

============================================================
✓ Sync complete:
  Datasets synced: 3
  Relationships added: 3
  Errors: 0

💾 Committing changes to supply_chain_ontology.json...
✓ Ontology updated
```

**Annotations:**
```
# Under the hood for ontology sync:
#
# 1. OntologySynchronizer loads existing ontology (or creates new one)
# 2. Detects ontology shortcode from existing object types (if any)
# 3. For EACH dataset:
#    a) CSVSchemaAnalyzer re-analyzes the CSV
#    b) OntologyEditor.add_object_type():
#       - Generates ID: {shortcode}.orders
#       - Sets primary key: order_id
#       - Links backing dataset: ri.foundry.main.dataset.a1b2c3d4...
#       - Creates datasource with generated RID
#    c) OntologyEditor.add_property() for each column:
#       - order_id: STRING (searchable)
#       - product_id: STRING (searchable)
#       - supplier_id: STRING (searchable)
#       - quantity: LONG (sortable)
#       - order_date: TIMESTAMP (sortable)
#       - status: STRING (searchable)
#       - Each property links to CSV column via datasourceColumn
#
# 4. ForeignKeyAnalyzer infers relationships:
#    a) Finds products.supplier_id → suppliers.supplier_id (HIGH)
#    b) Finds orders.product_id → products.product_id (HIGH)
#    c) Finds orders.supplier_id → suppliers.supplier_id (HIGH)
#
# 5. OntologyEditor.add_relationship() for each:
#    - Generates relationship IDs
#    - Links from/to object types
#    - Creates bidirectional references
#
# 6. Ontology saved to supply_chain_ontology.json
#
# 7. FoundryStateManager updates:
#    {
#      "ontology_sync": {
#        "last_sync": "2025-01-19T14:32:00",
#        "ontology_file": "supply_chain_ontology.json",
#        "synced_datasets": ["orders", "products", "suppliers"]
#      }
#    }
```

### Final Terminal Output:

```
============================================================
📊 Upload Summary
============================================================

Total: 3
Successful: 3
Failed: 0

✓ Successful uploads:
  orders: 3 rows
    RID: ri.foundry.main.dataset.a1b2c3d4...
  products: 4 rows
    RID: ri.foundry.main.dataset.e5f6g7h8...
  suppliers: 3 rows
    RID: ri.foundry.main.dataset.i9j0k1l2...

============================================================
📊 Foundry State Summary
============================================================
Created: 2025-01-19T14:30:00
Last Updated: 2025-01-19T14:32:30

Datasets: 3
Folders: 1
Projects: 0
CSV Mappings: 3
Upload History: 3 records

Ontology Sync:
  Last Sync: 2025-01-19T14:32:00
  File: supply_chain_ontology.json
  Synced Datasets: 3
```

---

## Step 4: Verify Results

### Check State File

```bash
cat .foundry-state.json
```

```json
{
  "version": "1.0",
  "created_at": "2025-01-19T14:30:00.123456",
  "last_updated": "2025-01-19T14:32:30.654321",
  "datasets": {
    "orders": {
      "rid": "ri.foundry.main.dataset.a1b2c3d4...",
      "csv_file": "./supply-chain-data/orders.csv",
      "schema": null,
      "parent_folder_rid": "ri.foundry.main.folder.d4e5f6a7...",
      "created_at": "2025-01-19T14:31:00.111111"
    },
    "products": {
      "rid": "ri.foundry.main.dataset.e5f6g7h8...",
      "csv_file": "./supply-chain-data/products.csv",
      "schema": null,
      "parent_folder_rid": "ri.foundry.main.folder.d4e5f6a7...",
      "created_at": "2025-01-19T14:31:15.222222"
    },
    "suppliers": {
      "rid": "ri.foundry.main.dataset.i9j0k1l2...",
      "csv_file": "./supply-chain-data/suppliers.csv",
      "schema": null,
      "parent_folder_rid": "ri.foundry.main.folder.d4e5f6a7...",
      "created_at": "2025-01-19T14:31:30.333333"
    }
  },
  "folders": {
    "Supply Chain Data": {
      "rid": "ri.foundry.main.folder.d4e5f6a7...",
      "parent_folder_rid": null,
      "created_at": "2025-01-19T14:30:30.444444"
    }
  },
  "projects": {},
  "csv_mappings": {
    "./supply-chain-data/orders.csv": {
      "dataset_name": "orders",
      "dataset_rid": "ri.foundry.main.dataset.a1b2c3d4..."
    },
    "./supply-chain-data/products.csv": {
      "dataset_name": "products",
      "dataset_rid": "ri.foundry.main.dataset.e5f6g7h8..."
    },
    "./supply-chain-data/suppliers.csv": {
      "dataset_name": "suppliers",
      "dataset_rid": "ri.foundry.main.dataset.i9j0k1l2..."
    }
  },
  "upload_history": [
    {
      "csv_file": "./supply-chain-data/orders.csv",
      "dataset_name": "orders",
      "dataset_rid": "ri.foundry.main.dataset.a1b2c3d4...",
      "row_count": 3,
      "status": "success",
      "error": null,
      "timestamp": "2025-01-19T14:31:00.555555"
    },
    {
      "csv_file": "./supply-chain-data/products.csv",
      "dataset_name": "products",
      "dataset_rid": "ri.foundry.main.dataset.e5f6g7h8...",
      "row_count": 4,
      "status": "success",
      "error": null,
      "timestamp": "2025-01-19T14:31:15.666666"
    },
    {
      "csv_file": "./supply-chain-data/suppliers.csv",
      "dataset_name": "suppliers",
      "dataset_rid": "ri.foundry.main.dataset.i9j0k1l2...",
      "row_count": 3,
      "status": "success",
      "error": null,
      "timestamp": "2025-01-19T14:31:30.777777"
    }
  ],
  "ontology_sync": {
    "last_sync": "2025-01-19T14:32:00.888888",
    "ontology_file": "supply_chain_ontology.json",
    "synced_datasets": [
      "orders",
      "products",
      "suppliers"
    ]
  }
}
```

**Purpose:** This file ensures idempotency - if you run the agent again, it will skip these datasets since they're already uploaded.

---

### Check Ontology Structure

```bash
cat supply_chain_ontology.json | jq '.objectTypes[] | {apiName, primaryKey, properties: .properties | length}'
```

```json
{
  "apiName": "xyz123.orders",
  "primaryKey": "order_id",
  "properties": 6
}
{
  "apiName": "xyz123.products",
  "primaryKey": "product_id",
  "properties": 6
}
{
  "apiName": "xyz123.suppliers",
  "primaryKey": "supplier_id",
  "properties": 5
}
```

```bash
# Check relationships
cat supply_chain_ontology.json | jq '.relationships[] | {apiName, from: .objectTypeApiName, to: .objectTypeApiNameB}'
```

```json
{
  "apiName": "products_to_suppliers",
  "from": "xyz123.products",
  "to": "xyz123.suppliers"
}
{
  "apiName": "orders_to_products",
  "from": "xyz123.orders",
  "to": "xyz123.products"
}
{
  "apiName": "orders_to_suppliers",
  "from": "xyz123.orders",
  "to": "xyz123.suppliers"
}
```

---

### Validate Ontology

```bash
pixi run validate supply_chain_ontology.json
```

```
🔍 Validating ontology: supply_chain_ontology.json
============================================================

✓ Valid JSON structure
✓ Ontology metadata present
✓ All object types have valid structure
✓ All properties have valid types
✓ All relationships reference existing object types
✓ No duplicate RIDs found
✓ All backing datasets referenced

============================================================
✓ Validation complete: 0 errors, 0 warnings
============================================================

Summary:
  Object Types: 3
  Properties: 17 total
  Relationships: 3
  Action Types: 0
```

---

## Step 5: Incremental Update (Adding New CSV)

Let's say you get a new CSV file with customer data:

```bash
cd supply-chain-data

cat > customers.csv << 'EOF'
customer_id,customer_name,email,country,total_orders
CUST001,TechCorp,orders@techcorp.com,USA,25
CUST002,BuildMart,purchasing@buildmart.com,Canada,18
CUST003,Innovate Ltd,sales@innovate.com,UK,42
EOF

cd ..
```

Now run the agent again:

```bash
pixi run agent --csv-dir ./supply-chain-data --ontology supply_chain_ontology.json
```

### Terminal Output:

```
🚀 Foundry Agent - Interactive CSV Upload
============================================================

✓ Found 4 CSV files:
  1. customers.csv
  2. orders.csv
  3. products.csv
  4. suppliers.csv

📊 Analyzing 4 CSV files...
============================================================

customers.csv
  Rows: 3
  Columns: 5
  Primary Key: customer_id (confidence: 70)
  Foreign Keys: None detected

orders.csv
  ⚠️  CSV './supply-chain-data/orders.csv' already uploaded to orders
   Use --force to re-upload

products.csv
  ⚠️  CSV './supply-chain-data/products.csv' already uploaded to products
   Use --force to re-upload

suppliers.csv
  ⚠️  CSV './supply-chain-data/suppliers.csv' already uploaded to suppliers
   Use --force to re-upload

... [continues with only customers.csv being uploaded]
```

**Annotations:**
```
# Under the hood:
# 1. Agent loads .foundry-state.json
# 2. Checks csv_mappings for each file:
#    - orders.csv: FOUND in mappings → skip
#    - products.csv: FOUND in mappings → skip
#    - suppliers.csv: FOUND in mappings → skip
#    - customers.csv: NOT FOUND → upload
# 3. Only customers.csv gets uploaded
# 4. Ontology sync only adds the "customers" object type
# 5. State file updated with new dataset
```

---

## Key Takeaways

### ✅ What Happened

1. **3 CSV files** → **3 Foundry datasets** in organized folder
2. **Automatic type inference**: `unit_price` → `DOUBLE`, `stock_quantity` → `LONG`, etc.
3. **3 object types** created in ontology with proper backing datasets
4. **17 properties** auto-generated from CSV columns
5. **3 relationships** inferred from foreign keys
6. **Complete state tracking** in `.foundry-state.json` for future operations
7. **Idempotent**: Re-running skips already uploaded files

### 🔧 State Files Created

- `.foundry-state.json` - Tracks all RIDs and upload history
- `supply_chain_ontology.json` - Complete ontology with types, properties, relationships

### 🌐 Foundry Resources Created

- 1 Folder: "Supply Chain Data"
- 3 Datasets: orders, products, suppliers
- All datasets linked to ontology object types

### 🎯 Next Steps

You can now:
- Add LLM descriptions: `pixi run describe describe-folder ri.foundry.main.folder.d4e5f6a7...`
- Manually refine ontology: `pixi run ontology begin supply_chain_ontology.json`
- Upload to Foundry: Use Foundry UI or API to publish
- Add more datasets incrementally: Just add CSVs and re-run

---

## Advanced: Automatic Mode

For scripting/automation, use auto mode:

```bash
pixi run agent \
  --csv-dir ./supply-chain-data \
  --ontology supply_chain_ontology.json \
  --parent-folder ri.foundry.main.folder.d4e5f6a7... \
  --auto
```

This runs the entire workflow with **no prompts** - perfect for CI/CD pipelines!
