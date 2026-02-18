# Minimal Valid ODCS Contracts

## Absolute Minimum Contract

This is the smallest valid ODCS contract that will pass Pydantic validation.

```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "minimal-contract"
  version: "1.0.0"
  status: "active"
  owner: "data-team"
  contact: "team@company.com"

scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"

technical_ingestion:
  environment:
    region: "us-east-1"
  source:
    type: "postgresql"
    host: "db.example.com"
  target:
    type: "s3"
    bucket: "data-lake"

functional_ingestion:
  environment:
    execution_role: "arn:aws:iam::123:role/Role"
  ingestion:
    type: "snapshot"
    mode: "full"
  source:
    location: "s3://source/"
    format: "csv"
  target:
    table_name: "table"
    database: "db"
    schema: "public"
```

## Daily Batch Contract

Simple daily batch processing contract.

```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "daily-batch-simple"
  version: "1.0.0"
  status: "active"
  description: "Daily batch processing"
  owner: "data-team"
  contact: "team@company.com"

scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
    timezone: "UTC"
  timeout: 3600

technical_ingestion:
  environment:
    region: "us-east-1"
    vpc_id: "vpc-123"
  source:
    type: "sql-server"
    connection:
      host: "db.example.com"
      port: 1433
      database: "production"
  target:
    type: "s3"
    bucket: "data-lake-raw"
    prefix: "data/"
    format: "parquet"

functional_ingestion:
  environment:
    execution_role: "arn:aws:iam::123:role/DataRole"
    temp_storage: "s3://temp/"
  ingestion:
    type: "snapshot"
    mode: "full"
    accept_empty: false
  source:
    file_pattern: "*.parquet"
    location: "s3://staging/"
    format: "parquet"
  target:
    table_name: "customers"
    database: "analytics"
    schema: "public"
    write_mode: "overwrite"
```

## Incremental Load Contract

Contract for incremental data loading.

```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "incremental-load"
  version: "1.0.0"
  status: "active"
  description: "Hourly incremental load"
  tags:
    - "incremental"
    - "hourly"
  owner: "data-team"
  contact: "team@company.com"

scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 * * * *"
    timezone: "UTC"
  timeout: 1800

technical_ingestion:
  environment:
    region: "us-east-1"
  source:
    type: "postgresql"
    connection:
      host: "db.example.com"
      port: 5432
      database: "app_db"
      schema: "public"
    query: "SELECT * FROM orders WHERE updated_at > :watermark"
  target:
    type: "s3"
    bucket: "data-lake"
    prefix: "orders/"
    format: "parquet"

functional_ingestion:
  environment:
    execution_role: "arn:aws:iam::123:role/Role"
  ingestion:
    type: "accumulation"
    mode: "incremental"
    accept_empty: true
  source:
    location: "s3://staging/orders/"
    format: "parquet"
  target:
    table_name: "fact_orders"
    database: "warehouse"
    schema: "public"
    write_mode: "append"
```

## Contract with Anonymization

Contract including PII anonymization.

```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "customer-with-anonymization"
  version: "1.0.0"
  status: "active"
  description: "Customer data with PII anonymization"
  tags:
    - "pii"
    - "anonymization"
  owner: "data-team"
  contact: "team@company.com"

scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
    timezone: "UTC"
  timeout: 7200

technical_ingestion:
  environment:
    region: "us-east-1"
  source:
    type: "sql-server"
    connection:
      host: "crm.example.com"
      port: 1433
      database: "crm_prod"
  target:
    type: "s3"
    bucket: "data-lake"
    prefix: "customers/"
    format: "parquet"

functional_ingestion:
  environment:
    execution_role: "arn:aws:iam::123:role/Role"
    temp_storage: "s3://temp/processing/"
  ingestion:
    type: "snapshot"
    mode: "full"
    accept_empty: false
  source:
    location: "s3://staging/customers/"
    format: "parquet"
  target:
    table_name: "dim_customers"
    database: "analytics"
    schema: "public"
    write_mode: "overwrite"
  anonymization:
    enabled: true
    methods:
      email:
        type: "hash"
        algorithm: "sha256"
      phone:
        type: "mask"
        pattern: "XXX-XXX-{last4}"
      ssn:
        type: "tokenize"
```

## Contract with Dependencies

Contract with upstream and downstream dependencies.

```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "with-dependencies"
  version: "1.0.0"
  status: "active"
  description: "Contract with dependencies"
  owner: "data-team"
  contact: "team@company.com"

scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 3 * * *"
    timezone: "UTC"
  timeout: 3600
  dependencies:
    in:
      - contract_id: "customer-extract"
        condition: "success"
      - contract_id: "order-extract"
        condition: "success"
    out:
      - contract_id: "analytics-aggregation"

technical_ingestion:
  environment:
    region: "us-east-1"
  source:
    type: "s3"
    bucket: "staging"
    prefix: "joined-data/"
  target:
    type: "s3"
    bucket: "data-lake"
    prefix: "processed/"
    format: "parquet"

functional_ingestion:
  environment:
    execution_role: "arn:aws:iam::123:role/Role"
  ingestion:
    type: "snapshot"
    mode: "full"
    accept_empty: false
  source:
    location: "s3://staging/joined/"
    format: "parquet"
  target:
    table_name: "customer_orders"
    database: "analytics"
    schema: "public"
    write_mode: "overwrite"
```

## Streaming Contract

Contract for continuous streaming data.

```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "streaming-events"
  version: "1.0.0"
  status: "active"
  description: "Real-time event streaming"
  tags:
    - "streaming"
    - "real-time"
  owner: "data-team"
  contact: "team@company.com"

scheduling:
  scheduler: "databricks"
  schedule:
    type: "continuous"
    checkpoint_interval: 60

technical_ingestion:
  environment:
    region: "us-west-2"
    databricks_workspace: "https://company.databricks.com"
  source:
    type: "kafka"
    bootstrap_servers:
      - "kafka-1:9092"
      - "kafka-2:9092"
    topic: "user-events"
    consumer_group: "analytics"
  target:
    type: "s3"
    bucket: "data-lake-streaming"
    prefix: "events/"
    format: "parquet"

functional_ingestion:
  environment:
    execution_role: "arn:aws:iam::123:role/StreamingRole"
    checkpoint_location: "s3://checkpoints/events/"
  ingestion:
    type: "accumulation"
    mode: "incremental"
    accept_empty: true
  source:
    format: "json"
    schema_location: "s3://schemas/events.json"
  target:
    table_name: "fact_events"
    database: "streaming"
    schema: "public"
    write_mode: "append"
```

## Common Patterns

### Pattern 1: Daily Full Refresh
```yaml
scheduling:
  schedule:
    cron: "0 2 * * *"
functional_ingestion:
  ingestion:
    type: "snapshot"
    mode: "full"
```

### Pattern 2: Hourly Incremental
```yaml
scheduling:
  schedule:
    cron: "0 * * * *"
functional_ingestion:
  ingestion:
    type: "accumulation"
    mode: "incremental"
```

### Pattern 3: Weekly Aggregation
```yaml
scheduling:
  schedule:
    cron: "0 3 * * 1"
functional_ingestion:
  ingestion:
    type: "consolidation"
    mode: "full"
```

## Validation Checklist

Before submitting a contract, verify:

- [ ] All required fields present in metadata
- [ ] `kind` is exactly "DataContract"
- [ ] `status` is one of: active, draft, deprecated, retired
- [ ] `scheduler` is valid orchestrator name
- [ ] `schedule` contains required scheduling info
- [ ] `technical_ingestion` has environment, source, target
- [ ] `functional_ingestion` has environment, ingestion, source, target
- [ ] `ingestion.type` is valid enum value
- [ ] `ingestion.mode` is valid enum value
- [ ] No extra fields not in schema
- [ ] All dict fields are properly structured
