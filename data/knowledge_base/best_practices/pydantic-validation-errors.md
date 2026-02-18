# Pydantic Validation Errors - Troubleshooting Guide

## Common Validation Errors

### Error: "Extra inputs are not permitted"

**Cause**: Field name not in Pydantic schema

**Example**:
```yaml
# ❌ Wrong - scheduleCronExpression doesn't exist
scheduling:
  scheduleCronExpression: "0 2 * * *"
  timezone: "UTC"

# ✅ Correct - Use schedule dict
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
    timezone: "UTC"
```

**Common Mistakes**:
- `scheduleCronExpression` → Use `schedule.cron`
- `source_type` → Use `source.type`
- `source_system` → Use `source` dict
- `tables` → Use `target.table_name`
- `columns` → Not in schema, use target dict

**Fix**: Remove the extra field or use the correct field name from the schema.

---

### Error: "Field required"

**Cause**: Missing required field in Pydantic model

**Required Fields by Section**:

**Metadata**:
- `api_version`
- `kind`
- `id`
- `version`
- `status`
- `owner`
- `contact`

**Scheduling**:
- `scheduler`
- `schedule`

**Technical Ingestion**:
- `environment`
- `source`
- `target`

**Functional Ingestion**:
- `environment`
- `ingestion`
- `source`
- `target`

**Example**:
```yaml
# ❌ Wrong - Missing scheduler
scheduling:
  schedule:
    cron: "0 2 * * *"

# ✅ Correct - All required fields
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
```

---

### Error: "Input should be a valid string"

**Cause**: Field expects string but got different type

**Example**:
```yaml
# ❌ Wrong - kind without quotes
metadata:
  kind: DataContract

# ✅ Correct - kind as string
metadata:
  kind: "DataContract"
```

**Common Cases**:
- `kind: DataContract` → `kind: "DataContract"`
- `status: active` → `status: "active"`
- `api_version: 1.0.0` → `api_version: "1.0.0"`

---

### Error: "Input should be a valid dictionary"

**Cause**: Field expects dict but got string or other type

**Example**:
```yaml
# ❌ Wrong - schedule as string
scheduling:
  scheduler: "airflow"
  schedule: "0 2 * * *"

# ✅ Correct - schedule as dict
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
    timezone: "UTC"
```

**Common Cases**:
- `schedule: "cron"` → `schedule: {cron: "..."}`
- `environment: "prod"` → `environment: {region: "..."}`
- `source: "db"` → `source: {type: "...", connection: {...}}`

---

### Error: "Input should be a valid integer"

**Cause**: Field expects integer but got string

**Example**:
```yaml
# ❌ Wrong - timeout as string
scheduling:
  timeout: "3600"

# ✅ Correct - timeout as integer
scheduling:
  timeout: 3600
```

---

### Error: "Input should be a valid list"

**Cause**: Field expects list but got single value

**Example**:
```yaml
# ❌ Wrong - tags as string
metadata:
  tags: "customer"

# ✅ Correct - tags as list
metadata:
  tags:
    - "customer"
    - "daily"
```

---

## Schema Compliance Checklist

### Metadata Section
```yaml
metadata:
  api_version: "1.0.0"        # ✓ String, required
  kind: "DataContract"        # ✓ String, required, exact value
  id: "contract-id"           # ✓ String, required
  version: "1.0.0"            # ✓ String, required
  status: "active"            # ✓ String, required
  description: "..."          # ✓ String, optional
  tags: ["tag1", "tag2"]      # ✓ List[string], optional
  owner: "team"               # ✓ String, required
  contact: "email@co.com"     # ✓ String, required
```

### Scheduling Section
```yaml
scheduling:
  scheduler: "airflow"        # ✓ String, required
  schedule:                   # ✓ Dict, required
    cron: "0 2 * * *"
    timezone: "UTC"
  timeout: 3600               # ✓ Integer, optional
  dependencies:               # ✓ Dict, optional
    in: [...]
    out: [...]
  execution_window:           # ✓ Dict, optional
    start_time: "00:00"
```

### Technical Ingestion Section
```yaml
technical_ingestion:
  environment:                # ✓ Dict, required
    region: "us-east-1"
  source:                     # ✓ Dict, required
    type: "postgresql"
    connection: {...}
  target:                     # ✓ Dict, required
    type: "s3"
    bucket: "..."
```

### Functional Ingestion Section
```yaml
functional_ingestion:
  environment:                # ✓ Dict, required
    execution_role: "..."
  ingestion:                  # ✓ Dict, required
    type: "snapshot"
    mode: "full"
  source:                     # ✓ Dict, required
    location: "..."
    format: "csv"
  target:                     # ✓ Dict, required
    table_name: "..."
    database: "..."
    schema: "..."
  anonymization:              # ✓ Dict, optional
    enabled: false
```

---

## Validation Process

1. **YAML Parsing**: Contract must be valid YAML
2. **Schema Validation**: All fields must match Pydantic schema
3. **Type Validation**: Field types must match expected types
4. **Required Fields**: All required fields must be present
5. **Extra Fields**: No extra fields allowed (extra="forbid")

---

## Quick Fixes

### Fix 1: Remove Extra Fields
```yaml
# Before
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "contract"
  version: "1.0.0"
  status: "active"
  owner: "team"
  contact: "email"
  domain: "finance"          # ❌ Extra field
  team: "data-team"          # ❌ Extra field

# After
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "contract"
  version: "1.0.0"
  status: "active"
  owner: "team"
  contact: "email"
  description: "Finance domain, data-team"  # ✓ Use description
```

### Fix 2: Correct Field Names
```yaml
# Before
scheduling:
  scheduleCronExpression: "0 2 * * *"  # ❌ Wrong field name
  timezone: "UTC"

# After
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
    timezone: "UTC"
```

### Fix 3: Use Correct Types
```yaml
# Before
scheduling:
  timeout: "3600"            # ❌ String instead of integer

# After
scheduling:
  timeout: 3600              # ✓ Integer
```

### Fix 4: Structure Dicts Properly
```yaml
# Before
technical_ingestion:
  source_type: "postgresql"  # ❌ Flat structure
  host: "db.example.com"
  port: 5432

# After
technical_ingestion:
  environment:
    region: "us-east-1"
  source:
    type: "postgresql"
    connection:
      host: "db.example.com"
      port: 5432
  target:
    type: "s3"
    bucket: "data-lake"
```

---

## Debugging Tips

### 1. Check Field Names
Compare your YAML against the Pydantic schema reference.

### 2. Verify Required Fields
Ensure all required fields are present in each section.

### 3. Check Data Types
- Strings need quotes: `"value"`
- Integers don't: `3600`
- Dicts need structure: `{key: value}`
- Lists need dashes: `- item`

### 4. Use Validation Tools
```python
import yaml
from backend.models.odcs_models import DataContract

# Load and validate
with open("contract.yaml") as f:
    data = yaml.safe_load(f)
    
try:
    contract = DataContract(**data)
    print("✓ Valid contract")
except Exception as e:
    print(f"✗ Validation error: {e}")
```

---

## Prevention

### 1. Use Templates
Start with a minimal valid contract and modify it.

### 2. Follow Schema
Always refer to the Pydantic schema reference.

### 3. Validate Early
Validate contracts before submitting to production.

### 4. Use IDE Support
Configure your IDE to validate YAML against JSON schema.

---

## Resources

- [Pydantic Schema Reference](../schemas/pydantic-schema-reference.md)
- [Minimal Valid Contracts](../examples/minimal-valid-contracts.md)
- [Complete Contract Examples](../examples/complete_contracts.md)
