# ODCS Ingestion Configuration - Complete Guide

## Overview

Ingestion configuration defines how data flows from source systems to target storage. ODCS supports two ingestion models: **Technical Ingestion** (infrastructure-focused) and **Functional Ingestion** (business-focused).

## Ingestion Types

### Snapshot
**Purpose**: Complete data replacement on each execution.

**When to use**:
- Small datasets (< 1GB)
- Data without reliable change tracking
- Dimension tables that change infrequently
- Reference data

**Example**:
```yaml
ingestion:
  type: snapshot
  mode: full
  accept_empty: false
```

**Best Practices**:
- Set `accept_empty: false` to prevent accidental data deletion
- Schedule during low-traffic periods
- Monitor execution time trends

### Accumulation
**Purpose**: Append-only data loading without updates.

**When to use**:
- Event logs and audit trails
- Time-series data
- Immutable transaction records
- IoT sensor data

**Example**:
```yaml
ingestion:
  type: accumulation
  mode: incremental
  watermark_column: event_timestamp
```

**Best Practices**:
- Always use incremental mode
- Define clear watermark column
- Implement deduplication if source can send duplicates

### Consolidation
**Purpose**: Merge data from multiple sources with conflict resolution.

**When to use**:
- Multi-source master data
- Data reconciliation scenarios
- Cross-system data integration

**Example**:
```yaml
ingestion:
  type: consolidation
  mode: incremental
  merge_strategy: last_write_wins
  conflict_resolution:
    strategy: source_priority
    priority_order: [crm, erp, legacy]
```

### SCD Type 2
**Purpose**: Track historical changes with effective dates.

**When to use**:
- Customer dimension with address changes
- Product catalog with price history
- Employee records with role changes

**Example**:
```yaml
ingestion:
  type: scd2
  mode: incremental
  effective_date_column: valid_from
  expiration_date_column: valid_to
  current_flag_column: is_current
```

## Ingestion Modes

### Full Mode
**Behavior**: Process entire dataset on each run.

**Pros**:
- Simple to implement
- No change tracking needed
- Guaranteed consistency

**Cons**:
- High resource usage
- Longer execution time
- Not suitable for large datasets

**Use Cases**:
- Small reference tables
- Daily dimension refreshes
- Data quality validation runs

### Incremental Mode
**Behavior**: Process only new or changed records.

**Pros**:
- Efficient resource usage
- Faster execution
- Scalable to large datasets

**Cons**:
- Requires change tracking
- More complex logic
- Potential for missed changes

**Requirements**:
- Watermark column (timestamp or sequence)
- Reliable change detection
- Proper error handling

## Technical Ingestion

### Structure
```yaml
technical_ingestion:
  environment:
    region: us-east-1
    vpc_id: vpc-12345
    subnet_ids: [subnet-abc, subnet-def]
  
  source:
    type: sql-server
    connection:
      host: db.example.com
      port: 1433
      database: production
      schema: dbo
      authentication: iam
    
  target:
    type: s3
    bucket: data-lake-raw
    prefix: customer_data/
    format: parquet
    compression: snappy
```

### Source Types

#### SQL Server
```yaml
source:
  type: sql-server
  connection:
    host: sqlserver.example.com
    port: 1433
    database: sales_db
    schema: dbo
    authentication: iam
  query: |
    SELECT * FROM customers
    WHERE modified_date > @watermark
```

#### PostgreSQL
```yaml
source:
  type: postgresql
  connection:
    host: postgres.example.com
    port: 5432
    database: analytics
    schema: public
    ssl_mode: require
  query: |
    SELECT * FROM orders
    WHERE created_at > $1
```

#### S3
```yaml
source:
  type: s3
  bucket: source-data
  prefix: incoming/
  format: csv
  delimiter: ","
  header: true
  encoding: utf-8
```

#### REST API
```yaml
source:
  type: rest-api
  endpoint: https://api.example.com/v1/customers
  method: GET
  authentication:
    type: oauth2
    token_url: https://auth.example.com/token
  pagination:
    type: offset
    page_size: 1000
```

### Target Types

#### S3
```yaml
target:
  type: s3
  bucket: data-lake-processed
  prefix: customers/year={year}/month={month}/
  format: parquet
  compression: snappy
  partitioning:
    columns: [year, month, day]
    strategy: hive
```

#### Redshift
```yaml
target:
  type: redshift
  cluster: analytics-cluster
  database: warehouse
  schema: staging
  table: customers_staging
  distribution_key: customer_id
  sort_keys: [created_date]
```

#### Snowflake
```yaml
target:
  type: snowflake
  account: xy12345.us-east-1
  warehouse: COMPUTE_WH
  database: ANALYTICS
  schema: STAGING
  table: CUSTOMERS
  clustering_keys: [customer_id, region]
```

## Functional Ingestion

### Structure
```yaml
functional_ingestion:
  environment:
    execution_role: arn:aws:iam::123456789:role/DataPipelineRole
    temp_storage: s3://temp-bucket/processing/
  
  ingestion:
    type: snapshot
    mode: full
    accept_empty: false
    validation_rules:
      - not_null: [customer_id, email]
      - unique: [customer_id]
  
  source:
    file_pattern: "customers_*.csv"
    location: s3://source-bucket/incoming/
    format: csv
    delimiter: ","
    encoding: utf-8
    skip_header: true
  
  target:
    table_name: dim_customers
    database: analytics
    schema: public
    write_mode: overwrite
  
  anonymization:
    enabled: true
    methods:
      email: hash_sha256
      phone: mask_partial
      ssn: tokenize
```

### Anonymization Methods

#### Hashing
```yaml
anonymization:
  methods:
    email:
      type: hash
      algorithm: sha256
      salt: ${SECRET_SALT}
```

#### Masking
```yaml
anonymization:
  methods:
    credit_card:
      type: mask
      pattern: "XXXX-XXXX-XXXX-{last4}"
    phone:
      type: mask
      pattern: "XXX-XXX-{last4}"
```

#### Tokenization
```yaml
anonymization:
  methods:
    ssn:
      type: tokenize
      token_service: vault
      vault_path: /v1/transform/encode/ssn
```

#### Generalization
```yaml
anonymization:
  methods:
    age:
      type: generalize
      buckets: [0-18, 19-30, 31-50, 51-70, 70+]
    zip_code:
      type: generalize
      precision: 3  # Keep only first 3 digits
```

## Common Patterns

### Daily Batch Processing
```yaml
scheduling:
  scheduler: airflow
  schedule:
    cron: "0 2 * * *"  # 2 AM daily
  timeout: 7200  # 2 hours

ingestion:
  type: snapshot
  mode: full
  
technical_ingestion:
  source:
    type: sql-server
    query: |
      SELECT * FROM customers
      WHERE DATE(modified_date) = DATEADD(day, -1, CAST(GETDATE() AS DATE))
```

### Real-time Streaming
```yaml
scheduling:
  scheduler: databricks
  schedule:
    type: continuous
  
ingestion:
  type: accumulation
  mode: incremental
  
technical_ingestion:
  source:
    type: kafka
    topic: customer-events
    consumer_group: analytics-pipeline
    offset_reset: latest
```

### Change Data Capture (CDC)
```yaml
ingestion:
  type: scd2
  mode: incremental
  
technical_ingestion:
  source:
    type: debezium
    connector: mysql-connector
    database: production
    tables: [customers, orders]
    snapshot_mode: initial
```

## Validation Rules

### Data Quality Checks
```yaml
functional_ingestion:
  ingestion:
    validation_rules:
      # Null checks
      - not_null: [customer_id, email, created_date]
      
      # Uniqueness
      - unique: [customer_id]
      - unique_combination: [email, account_id]
      
      # Format validation
      - regex:
          email: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"
          phone: "^\\+?[1-9]\\d{1,14}$"
      
      # Range validation
      - range:
          age: [0, 120]
          order_amount: [0, 1000000]
      
      # Referential integrity
      - foreign_key:
          customer_id: dim_customers.customer_id
          product_id: dim_products.product_id
```

## Error Handling

### Retry Strategy
```yaml
ingestion:
  error_handling:
    retry_policy:
      max_attempts: 3
      backoff_multiplier: 2
      initial_delay_seconds: 60
    
    failure_action: alert_and_skip
    dead_letter_queue: s3://errors/ingestion-failures/
```

### Data Quality Failures
```yaml
ingestion:
  validation_rules:
    on_failure: quarantine
    quarantine_location: s3://quarantine/failed-records/
    alert_threshold: 5  # Alert if >5% records fail
```

## Performance Optimization

### Partitioning Strategy
```yaml
target:
  partitioning:
    columns: [year, month, day]
    strategy: hive
    partition_size_mb: 128
```

### Parallel Processing
```yaml
ingestion:
  parallelism:
    enabled: true
    degree: 8
    partition_column: customer_id
```

### Compression
```yaml
target:
  format: parquet
  compression: snappy  # Fast compression
  # Options: none, snappy, gzip, lzo, brotli, zstd
```

## Monitoring and Observability

### Metrics to Track
- Records processed per second
- Data volume (GB processed)
- Execution duration
- Error rate
- Data quality score

### Alerting Thresholds
```yaml
monitoring:
  alerts:
    - metric: execution_duration
      threshold: 7200  # 2 hours
      action: notify_team
    
    - metric: error_rate
      threshold: 0.05  # 5%
      action: stop_pipeline
    
    - metric: data_quality_score
      threshold: 0.95
      action: quarantine_batch
```

## Best Practices Summary

1. **Choose the right ingestion type** based on data characteristics
2. **Use incremental mode** for large datasets (>1GB)
3. **Implement proper error handling** with retry logic
4. **Add data quality validation** at ingestion time
5. **Partition large datasets** for better query performance
6. **Monitor execution metrics** and set up alerts
7. **Document watermark columns** and change tracking logic
8. **Test with production-like data volumes**
9. **Implement anonymization** for sensitive data
10. **Use compression** to reduce storage costs

## Troubleshooting

### Common Issues

**Issue**: Incremental ingestion missing records
**Solution**: Verify watermark column is indexed and properly updated

**Issue**: High memory usage during full load
**Solution**: Implement batching or switch to incremental mode

**Issue**: Slow query performance on source
**Solution**: Add indexes on filter columns, optimize query

**Issue**: Data quality failures
**Solution**: Review validation rules, check source data quality

**Issue**: Timeout errors
**Solution**: Increase timeout, optimize query, add parallelism
