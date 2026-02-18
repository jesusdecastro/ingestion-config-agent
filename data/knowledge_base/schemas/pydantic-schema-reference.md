# ODCS Pydantic Schema Reference

## Complete DataContract Structure

```yaml
metadata:
  api_version: string (required)
  kind: string (required)
  id: string (required)
  version: string (required)
  status: string (required)
  description: string (optional)
  tags: list[string] (optional)
  owner: string (required)
  contact: string (required)

scheduling:
  scheduler: string (required)
  schedule: dict (required)
  timeout: integer (optional)
  dependencies: dict (optional)
  execution_window: dict (optional)

technical_ingestion:
  environment: dict (required)
  source: dict (required)
  target: dict (required)

functional_ingestion:
  environment: dict (required)
  ingestion: dict (required)
  source: dict (required)
  target: dict (required)
  anonymization: dict (optional)
```

## Metadata Section

**Pydantic Model**: `ContractMetadata`

**Required Fields**:
- `api_version`: Contract standard version (e.g., "1.0.0")
- `kind`: Must be "DataContract"
- `id`: Unique contract identifier (lowercase, hyphens allowed)
- `version`: Contract version (semantic versioning)
- `status`: Contract status (active, draft, deprecated, retired)
- `owner`: Team responsible for the contract
- `contact`: Contact email for support

**Optional Fields**:
- `description`: Purpose and use of the contract
- `tags`: Classification tags (list of strings)

**Example**:
```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "customer-data-pipeline"
  version: "1.0.0"
  status: "active"
  description: "Daily customer data ingestion"
  tags:
    - "customer"
    - "daily"
    - "pii"
  owner: "data-team"
  contact: "data@company.com"
```

## Scheduling Section

**Pydantic Model**: `SchedulingConfig`

**Required Fields**:
- `scheduler`: Orchestration tool (airflow, databricks, aws-step-functions)
- `schedule`: Dictionary with scheduling parameters

**Optional Fields**:
- `timeout`: Maximum execution time in seconds
- `dependencies`: IN and OUT conditions
- `execution_window`: Allowed execution time window

**Schedule Dictionary Structure**:
```yaml
schedule:
  cron: "0 2 * * *"      # Cron expression
  timezone: "UTC"         # IANA timezone
```

**Example**:
```yaml
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
    timezone: "UTC"
  timeout: 7200
  dependencies:
    in:
      - contract_id: "upstream-contract"
        condition: "success"
    out:
      - contract_id: "downstream-contract"
```

## Technical Ingestion Section

**Pydantic Model**: `TechnicalIngestion`

**Required Fields**:
- `environment`: Environment configuration (dict)
- `source`: Source connection parameters (dict)
- `target`: Target parameters (dict)

**Environment Dictionary**:
```yaml
environment:
  region: "us-east-1"
  vpc_id: "vpc-12345"
  subnet_ids:
    - "subnet-abc"
    - "subnet-def"
```

**Source Dictionary**:
```yaml
source:
  type: "sql-server"
  connection:
    host: "db.example.com"
    port: 1433
    database: "production"
    schema: "dbo"
    authentication: "iam"
  query: "SELECT * FROM customers"
```

**Target Dictionary**:
```yaml
target:
  type: "s3"
  bucket: "data-lake-raw"
  prefix: "customers/"
  format: "parquet"
  compression: "snappy"
  partitioning:
    columns: ["year", "month", "day"]
    strategy: "hive"
```

**Example**:
```yaml
technical_ingestion:
  environment:
    region: "us-east-1"
    vpc_id: "vpc-prod-123"
  source:
    type: "postgresql"
    connection:
      host: "db.example.com"
      port: 5432
      database: "analytics"
      schema: "public"
  target:
    type: "s3"
    bucket: "data-lake"
    prefix: "raw/customers/"
    format: "parquet"
```

## Functional Ingestion Section

**Pydantic Model**: `FunctionalIngestion`

**Required Fields**:
- `environment`: Environment configuration (dict)
- `ingestion`: Process parameters (dict)
- `source`: Source file information (dict)
- `target`: Output table details (dict)

**Optional Fields**:
- `anonymization`: Anonymization configuration (dict)

**Ingestion Dictionary**:
```yaml
ingestion:
  type: "snapshot"           # snapshot, accumulation, consolidation, scd2
  mode: "full"               # full, incremental
  accept_empty: false
  validation_rules:
    - not_null: ["customer_id", "email"]
    - unique: ["customer_id"]
```

**Source Dictionary**:
```yaml
source:
  file_pattern: "customers_*.csv"
  location: "s3://source-bucket/incoming/"
  format: "csv"
  delimiter: ","
  encoding: "utf-8"
```

**Target Dictionary**:
```yaml
target:
  table_name: "dim_customers"
  database: "analytics"
  schema: "public"
  write_mode: "overwrite"
```

**Anonymization Dictionary**:
```yaml
anonymization:
  enabled: true
  methods:
    email:
      type: "hash"
      algorithm: "sha256"
    phone:
      type: "mask"
      pattern: "XXX-XXX-{last4}"
```

**Example**:
```yaml
functional_ingestion:
  environment:
    execution_role: "arn:aws:iam::123:role/DataRole"
    temp_storage: "s3://temp-bucket/processing/"
  ingestion:
    type: "snapshot"
    mode: "full"
    accept_empty: false
  source:
    file_pattern: "data_*.csv"
    location: "s3://source-bucket/"
    format: "csv"
  target:
    table_name: "customers"
    database: "analytics"
    schema: "public"
    write_mode: "overwrite"
  anonymization:
    enabled: false
```

## Ingestion Types

**Enum**: `IngestionType`

**Valid Values**:
- `snapshot`: Complete data replacement
- `accumulation`: Append-only loading
- `consolidation`: Multi-source merge
- `scd2`: Slowly changing dimension type 2

## Ingestion Modes

**Enum**: `IngestionMode`

**Valid Values**:
- `full`: Process entire dataset
- `incremental`: Process only new/changed records

## Validation Rules

**Pydantic Configuration**:
- `extra="forbid"`: No extra fields allowed
- `validate_assignment=True`: Validate on assignment
- `str_strip_whitespace=True`: Strip whitespace from strings
- `use_enum_values=True`: Use enum values directly

**Common Validation Errors**:
1. **Extra inputs are not permitted**: Field not in schema
2. **Field required**: Missing required field
3. **Input should be a valid string**: Type mismatch
4. **Input should be a valid dictionary**: Expected dict, got other type

## Complete Minimal Example

```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "simple-contract"
  version: "1.0.0"
  status: "active"
  owner: "data-team"
  contact: "team@company.com"

scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
    timezone: "UTC"

technical_ingestion:
  environment:
    region: "us-east-1"
  source:
    type: "postgresql"
    connection:
      host: "db.example.com"
      port: 5432
      database: "prod"
  target:
    type: "s3"
    bucket: "data-lake"
    prefix: "raw/"
    format: "parquet"

functional_ingestion:
  environment:
    execution_role: "arn:aws:iam::123:role/Role"
  ingestion:
    type: "snapshot"
    mode: "full"
    accept_empty: false
  source:
    file_pattern: "*.csv"
    location: "s3://source/"
    format: "csv"
  target:
    table_name: "table"
    database: "db"
    schema: "public"
    write_mode: "overwrite"
```

## Field Type Reference

| Field | Type | Required | Default |
|-------|------|----------|---------|
| metadata.api_version | string | Yes | - |
| metadata.kind | string | Yes | - |
| metadata.id | string | Yes | - |
| metadata.version | string | Yes | - |
| metadata.status | string | Yes | - |
| metadata.description | string | No | None |
| metadata.tags | list[string] | No | None |
| metadata.owner | string | Yes | - |
| metadata.contact | string | Yes | - |
| scheduling.scheduler | string | Yes | - |
| scheduling.schedule | dict | Yes | - |
| scheduling.timeout | integer | No | None |
| scheduling.dependencies | dict | No | None |
| scheduling.execution_window | dict | No | None |
| technical_ingestion.environment | dict | Yes | - |
| technical_ingestion.source | dict | Yes | - |
| technical_ingestion.target | dict | Yes | - |
| functional_ingestion.environment | dict | Yes | - |
| functional_ingestion.ingestion | dict | Yes | - |
| functional_ingestion.source | dict | Yes | - |
| functional_ingestion.target | dict | Yes | - |
| functional_ingestion.anonymization | dict | No | None |
