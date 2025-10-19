# Quick Start Guide

Get from JSON to fake data generator in 60 seconds.

---

## Install Dependencies

```bash
pip3 install faker pydantic
```

---

## Basic Usage (3 commands)

```bash
# 1. Generate type definitions from your JSON
python3 condense_schema.py your_data.json --output types.py

# 2. Generate Pydantic + Faker models
python3 generate_faker.py types.py --output fakers.py

# 3. Generate fake data!
python3 -c "
from fakers import YourClassName
import json

fake_data = YourClassName.generate_fake()
print(json.dumps(fake_data.model_dump(), indent=2))
"
```

---

## Your Example (ontology-3.json)

```bash
# Generate types (93.2% reduction!)
python3 condense_schema.py ontology-3.json \
  --merge-threshold 0.8 \
  --output ontology_types.py

# Generate Faker models
python3 generate_faker.py ontology_types.py \
  --output ontology_faker.py

# Use them
python3 -c "
from ontology_faker import Properties, Status
import json

# Single object
prop = Properties.generate_fake()
print(json.dumps(prop.model_dump(), indent=2))

# Many objects
statuses = [Status.generate_fake() for _ in range(10)]
print(f'Generated {len(statuses)} fake statuses')
"
```

---

## Customize Fake Data

```python
from ontology_faker import Vehicle

# Random
v = Vehicle.generate_fake()

# With specific values
v = Vehicle.generate_fake(
    make="Tesla",
    model="Model 3",
    year=2024
)

# Batch generate
vehicles = [
    Vehicle.generate_fake(make="Tesla")
    for _ in range(100)
]
```

---

## Adjust Settings

### Too many types?
```bash
# Merge more aggressively (lower threshold)
python3 condense_schema.py data.json --merge-threshold 0.6
```

### Types merged too much?
```bash
# Merge less (higher threshold)
python3 condense_schema.py data.json --merge-threshold 0.9

# Or strictest mode
python3 condense_schema.py data.json --same-path-only
```

### Wrong optional detection?
```bash
# More fields required (higher threshold)
python3 condense_schema.py data.json --optional-threshold 0.95

# More fields optional (lower threshold)
python3 condense_schema.py data.json --optional-threshold 0.7
```

---

## Common Patterns

### Save fake data to file
```python
from ontology_faker import ActionTypes
import json

data = [ActionTypes.generate_fake().model_dump() for _ in range(100)]

with open('fake_actions.json', 'w') as f:
    json.dump(data, f, indent=2)
```

### Use in tests
```python
def test_action_validation():
    from ontology_faker import ActionTypes

    # Generate test case
    action = ActionTypes.generate_fake(apiName="test-action")

    # Test
    assert validate_action(action)
```

### Mock API
```python
from fastapi import FastAPI
from ontology_faker import Properties

app = FastAPI()

@app.get("/props/{id}")
def get_prop(id: str):
    return Properties.generate_fake(id=id).model_dump()
```

---

## That's It!

You're now generating fake data from your JSON in seconds.

See [README.md](README.md) for complete documentation.
See [SUMMARY.md](SUMMARY.md) for detailed project overview.
