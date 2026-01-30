# Complete ODCS DataContract Examples

## Example 1: E-Commerce Customer Data Pipeline

### Use Case
Daily batch processing of customer data from SQL Server to S3 data lake.

### Complete Contract
```yaml
dataContractSpecification: "1.0.0"

metadata:
  api_version: "1.0.0"
  kind: DataContract
  id: ecommerce-customer-data-v1
  version: "1.2.0"
  status: active
  description: "Daily customer data pipeline from production SQL Server to analytics data lake"
  tags:
    - customer-data
    - ecommerce
    - pii
    - daily-batch
  owner: data-engineering-team
  contact: data-eng@company.com

scheduling:
  scheduler: airflow
  schedule:
    cron: "0 2 * * *"  # 2 AM daily
    timezone: UTC
  timeout: 7200  # 2 hours
  dependencies:
    in:
      - contract_id: ecommerce-orders-v1
        condition: success
    out:
      - contract_id: customer-analytics-v1

ingestion:
  type: snapshot
  mode: full
  accept_empty: false

technical_ingestion:
  environment:
    region: us-east-1
    vpc_id: vpc-prod-12345
    subnet_ids:
      - subnet-private-1a
      - subnet-private-1b
  
  source:
    type: sql-server
    connection:
      host: prod-sqlserver.internal.company.com
      port: 1433
      database: ecommerce_prod
      schema: dbo
      authentication: iam
      ssl_enabled: true
    query: |
      SELECT 
        customer_id,
        email,
        first_name,
        last_name,
        phone,
        address_line1,
        address_line2,
        city,
        state,
        zip_code,
        country,
        created_date,
        modified_date,
        customer_status,
        loyalty_tier
      FROM customers
      WHERE modified_date >= DATEADD(day, -1, CAST(GETDATE() AS DATE))
  
  target:
    type: s3
    bucket: company-data-lake-raw
    prefix: customers/year={year}/month={month}/day={day}/
    format: parquet
    compression: snappy
    partitioning:
      columns: [year, month, day]
      strategy: hive

functional_ingestion:
  environment:
    execution_role: arn:aws:iam::123456789012:role/DataPipelineExecutionRole
    temp_storage: s3://company-temp-storage/customer-pipeline/
  
  ingestion:
    type: snapshot
    mode: full
    accept_empty: false
    validation_rules:
      - not_null: [customer_id, email, created_date]
      - unique: [customer_id]
      - regex:
          email: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"
  
  source:
    file_pattern: "customers_*.parquet"
    location: s3://company-data-lake-raw/customers/
    format: parquet
  
  target:
    table_name: dim_customers
    database: analytics
    schema: public
    write_mode: overwrite
  
  anonymization:
    enabled: true
    methods:
      email:
        type: hash
        algorithm: sha256
      phone:
        type: mask
        pattern: "XXX-XXX-{last4}"
      address_line1:
        type: generalize
        precision: city_level
```

### Key Features
- **Daily batch processing** at 2 AM UTC
- **Full snapshot** with validation
- **PII anonymization** for email and phone
- **Partitioned storage** by date
- **Dependency management** with upstream/downstream contracts

---

## Example 2: Real-Time IoT Sensor Data

### Use Case
Continuous streaming of IoT sensor data from Kafka to S3.

### Complete Contract
```yaml
dataContractSpecification: "1.0.0"

metadata:
  api_version: "1.0.0"
  kind: DataContract
  id: iot-sensor-telemetry-v1
  version: "2.0.0"
  status: active
  description: "Real-time IoT sensor telemetry data streaming pipeline"
  tags:
    - iot
    - streaming
    - real-time
    - sensors
  owner: iot-platform-team
  contact: iot-team@company.com

scheduling:
  scheduler: databricks
  schedule:
    type: continuous
    checkpoint_interval: 60  # seconds
  timeout: null  # No timeout for streaming

ingestion:
  type: accumulation
  mode: incremental
  accept_empty: true  # Streaming can have empty batches

technical_ingestion:
  environment:
    region: us-west-2
    databricks_workspace: https://company.cloud.databricks.com
  
  source:
    type: kafka
    bootstrap_servers:
      - kafka-1.internal.company.com:9092
      - kafka-2.internal.company.com:9092
      - kafka-3.internal.company.com:9092
    topic: sensor-telemetry
    consumer_group: analytics-streaming-pipeline
    offset_reset: latest
    security_protocol: SASL_SSL
    sasl_mechanism: PLAIN
  
  target:
    type: s3
    bucket: company-data-lake-streaming
    prefix: iot-telemetry/year={year}/month={month}/day={day}/hour={hour}/
    format: parquet
    compression: snappy
    partitioning:
      columns: [year, month, day, hour]
      strategy: hive
    write_mode: append

functional_ingestion:
  environment:
    execution_role: arn:aws:iam::123456789012:role/StreamingPipelineRole
    checkpoint_location: s3://company-checkpoints/iot-telemetry/
  
  ingestion:
    type: accumulation
    mode: incremental
    watermark_column: event_timestamp
    late_arrival_threshold: 300  # 5 minutes
    validation_rules:
      - not_null: [device_id, sensor_id, event_timestamp]
      - range:
          temperature: [-50, 150]
          humidity: [0, 100]
  
  source:
    format: json
    schema:
      device_id: string
      sensor_id: string
      event_timestamp: timestamp
      temperature: double
      humidity: double
      pressure: double
      battery_level: integer
  
  target:
    table_name: fact_sensor_telemetry
    database: iot_analytics
    schema: streaming
    write_mode: append
    merge_schema: true
```

### Key Features
- **Continuous streaming** from Kafka
- **Accumulation ingestion** for append-only data
- **Watermark-based processing** for late data
- **Hourly partitioning** for efficient queries
- **Schema evolution** support

---

## Example 3: Financial Transaction SCD Type 2

### Use Case
Track historical changes in customer account information with SCD Type 2.

### Complete Contract
```yaml
dataContractSpecification: "1.0.0"

metadata:
  api_version: "1.0.0"
  kind: DataContract
  id: finance-customer-accounts-scd2-v1
  version: "1.0.0"
  status: active
  description: "Customer account dimension with historical tracking (SCD Type 2)"
  tags:
    - finance
    - scd2
    - dimension
    - historical
  owner: finance-data-team
  contact: finance-data@company.com

scheduling:
  scheduler: airflow
  schedule:
    cron: "0 */4 * * *"  # Every 4 hours
    timezone: America/New_York
  timeout: 3600

ingestion:
  type: scd2
  mode: incremental
  accept_empty: false

technical_ingestion:
  environment:
    region: us-east-1
    vpc_id: vpc-finance-prod
  
  source:
    type: postgresql
    connection:
      host: finance-db.internal.company.com
      port: 5432
      database: core_banking
      schema: accounts
      ssl_mode: require
      authentication: iam
    query: |
      SELECT 
        account_id,
        customer_id,
        account_type,
        account_status,
        balance,
        currency,
        interest_rate,
        credit_limit,
        opened_date,
        modified_timestamp
      FROM customer_accounts
      WHERE modified_timestamp > :watermark
  
  target:
    type: redshift
    cluster: finance-analytics-cluster
    database: warehouse
    schema: dimensions
    table: dim_customer_accounts
    distribution_key: account_id
    sort_keys: [customer_id, valid_from]

functional_ingestion:
  environment:
    execution_role: arn:aws:iam::123456789012:role/FinanceDataPipelineRole
    temp_storage: s3://finance-temp/account-processing/
  
  ingestion:
    type: scd2
    mode: incremental
    watermark_column: modified_timestamp
    effective_date_column: valid_from
    expiration_date_column: valid_to
    current_flag_column: is_current
    business_keys: [account_id]
    tracked_columns:
      - account_status
      - balance
      - interest_rate
      - credit_limit
    validation_rules:
      - not_null: [account_id, customer_id, account_type]
      - unique: [account_id, valid_from]
      - range:
          balance: [0, 10000000]
          interest_rate: [0, 100]
  
  source:
    format: parquet
    location: s3://finance-staging/accounts/
  
  target:
    table_name: dim_customer_accounts
    database: warehouse
    schema: dimensions
    write_mode: merge
    merge_keys: [account_id, valid_from]
  
  anonymization:
    enabled: true
    methods:
      balance:
        type: generalize
        buckets: [0-1000, 1000-10000, 10000-50000, 50000+]
      credit_limit:
        type: generalize
        buckets: [0-5000, 5000-25000, 25000-100000, 100000+]
```

### Key Features
- **SCD Type 2** for historical tracking
- **Incremental processing** every 4 hours
- **Business key tracking** on account_id
- **Selective column tracking** for changes
- **Financial data anonymization**

---

## Example 4: Multi-Source Data Consolidation

### Use Case
Consolidate customer data from CRM, ERP, and legacy systems.

### Complete Contract
```yaml
dataContractSpecification: "1.0.0"

metadata:
  api_version: "1.0.0"
  kind: DataContract
  id: master-customer-consolidation-v1
  version: "1.5.0"
  status: active
  description: "Master customer data consolidated from multiple source systems"
  tags:
    - mdm
    - consolidation
    - multi-source
    - master-data
  owner: master-data-team
  contact: mdm-team@company.com

scheduling:
  scheduler: airflow
  schedule:
    cron: "0 3 * * *"  # 3 AM daily
  timeout: 10800  # 3 hours
  dependencies:
    in:
      - contract_id: crm-customer-extract-v1
        condition: success
      - contract_id: erp-customer-extract-v1
        condition: success
      - contract_id: legacy-customer-extract-v1
        condition: success

ingestion:
  type: consolidation
  mode: incremental
  accept_empty: false

technical_ingestion:
  environment:
    region: us-east-1
  
  source:
    type: multi-source
    sources:
      - name: crm
        type: s3
        bucket: company-staging
        prefix: crm/customers/
        format: parquet
        priority: 1  # Highest priority
      
      - name: erp
        type: s3
        bucket: company-staging
        prefix: erp/customers/
        format: parquet
        priority: 2
      
      - name: legacy
        type: s3
        bucket: company-staging
        prefix: legacy/customers/
        format: csv
        priority: 3  # Lowest priority
  
  target:
    type: s3
    bucket: company-data-lake-master
    prefix: master-data/customers/
    format: parquet
    compression: snappy

functional_ingestion:
  environment:
    execution_role: arn:aws:iam::123456789012:role/MDMPipelineRole
    temp_storage: s3://company-temp/mdm-processing/
  
  ingestion:
    type: consolidation
    mode: incremental
    watermark_column: source_modified_timestamp
    merge_strategy: source_priority
    conflict_resolution:
      strategy: source_priority
      priority_order: [crm, erp, legacy]
      field_specific_rules:
        email: most_recent  # Use most recently updated email
        phone: most_complete  # Use most complete phone number
        address: crm_preferred  # Always prefer CRM address
    deduplication:
      enabled: true
      match_keys: [email, phone]
      fuzzy_matching:
        enabled: true
        threshold: 0.85
        fields: [first_name, last_name]
    validation_rules:
      - not_null: [customer_id, email]
      - unique: [customer_id]
      - data_quality_score: 0.95
  
  source:
    format: parquet
    location: s3://company-staging/consolidated/
  
  target:
    table_name: master_customers
    database: mdm
    schema: golden
    write_mode: merge
    merge_keys: [customer_id]
  
  anonymization:
    enabled: false  # Master data kept for operational use
```

### Key Features
- **Multi-source consolidation** from 3 systems
- **Source priority** conflict resolution
- **Fuzzy matching** for deduplication
- **Field-specific merge rules**
- **Data quality scoring**

---

## Example 5: API Data Integration

### Use Case
Daily extraction of customer data from REST API to data warehouse.

### Complete Contract
```yaml
dataContractSpecification: "1.0.0"

metadata:
  api_version: "1.0.0"
  kind: DataContract
  id: api-customer-integration-v1
  version: "1.0.0"
  status: active
  description: "Customer data integration from external REST API"
  tags:
    - api
    - rest
    - external
    - incremental
  owner: integration-team
  contact: integrations@company.com

scheduling:
  scheduler: aws-step-functions
  schedule:
    cron: "0 1 * * *"  # 1 AM daily
  timeout: 3600
  retry_policy:
    max_attempts: 3
    backoff_multiplier: 2
    initial_delay_seconds: 300

ingestion:
  type: accumulation
  mode: incremental
  accept_empty: true

technical_ingestion:
  environment:
    region: us-east-1
    lambda_function: api-customer-extractor
  
  source:
    type: rest-api
    endpoint: https://api.partner.com/v2/customers
    method: GET
    authentication:
      type: oauth2
      token_url: https://auth.partner.com/oauth/token
      client_id: ${SECRET:api_client_id}
      client_secret: ${SECRET:api_client_secret}
      scope: customers:read
    headers:
      Accept: application/json
      User-Agent: CompanyDataPipeline/1.0
    pagination:
      type: cursor
      cursor_param: next_cursor
      page_size: 1000
    rate_limiting:
      requests_per_second: 10
      burst_size: 50
    incremental_params:
      modified_since: ${WATERMARK}
  
  target:
    type: s3
    bucket: company-data-lake-external
    prefix: partner-api/customers/date={date}/
    format: json
    compression: gzip

functional_ingestion:
  environment:
    execution_role: arn:aws:iam::123456789012:role/APIIntegrationRole
    temp_storage: s3://company-temp/api-processing/
  
  ingestion:
    type: accumulation
    mode: incremental
    watermark_column: modified_timestamp
    validation_rules:
      - not_null: [customer_id, email, modified_timestamp]
      - unique: [customer_id]
      - schema_validation: strict
  
  source:
    format: json
    location: s3://company-data-lake-external/partner-api/customers/
    schema:
      customer_id: string
      email: string
      first_name: string
      last_name: string
      company: string
      industry: string
      created_timestamp: timestamp
      modified_timestamp: timestamp
  
  target:
    table_name: external_customers
    database: integrations
    schema: partner_api
    write_mode: append
  
  anonymization:
    enabled: false  # External data already anonymized by partner
```

### Key Features
- **REST API integration** with OAuth2
- **Cursor-based pagination**
- **Rate limiting** compliance
- **Incremental extraction** using modified_since
- **Retry policy** for API failures

---

## Common Patterns Summary

| Pattern | Ingestion Type | Mode | Best For |
|---------|---------------|------|----------|
| Daily Batch | Snapshot | Full | Small datasets, dimension tables |
| Real-time Stream | Accumulation | Incremental | Event logs, IoT data |
| Historical Tracking | SCD2 | Incremental | Slowly changing dimensions |
| Multi-source MDM | Consolidation | Incremental | Master data management |
| API Integration | Accumulation | Incremental | External data sources |

## Validation Checklist

- [ ] All required metadata fields present
- [ ] Scheduling configuration appropriate for use case
- [ ] Ingestion type matches data characteristics
- [ ] Source connection details complete
- [ ] Target configuration optimized (partitioning, compression)
- [ ] Validation rules defined
- [ ] Anonymization configured for PII
- [ ] Error handling and retry logic defined
- [ ] Dependencies documented
- [ ] Monitoring and alerting configured
