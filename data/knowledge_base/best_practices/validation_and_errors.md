# ODCS Validation and Common Errors Guide

## Validation Overview

ODCS DataContracts undergo multiple validation layers:
1. **Schema Validation**: Field types and structure
2. **Business Rules**: ODCS-specific constraints
3. **Cross-field Validation**: Logical consistency
4. **Data Quality**: Runtime validation rules

## Common Validation Errors

### Metadata Section Errors

#### Error: "Contract ID is required"
**Cause**: Missing or empty `id` field in metadata section.

**Solution**:
```yaml
metadata:
  id: customer-data-pipeline-v1  # ✅ Required
```

**Best Practice**: Use kebab-case with descriptive names and version suffix.

---

#### Error: "Invalid version format"
**Cause**: Version doesn't follow semantic versioning (major.minor.patch).

**Examples**:
```yaml
# ❌ WRONG
version: "1.0"
version: "v1.0.0"
version: "1"

# ✅ CORRECT
version: "1.0.0"
version: "2.1.3"
version: "0.9.0"
```

---

#### Error: "Status must be one of: draft, active, deprecated"
**Cause**: Invalid status value.

**Solution**:
```yaml
metadata:
  status: active  # ✅ Valid values: draft, active, deprecated
```

**Lifecycle**:
- `draft` → New contracts under development
- `active` → Production-ready contracts
- `deprecated` → Contracts being phased out

---

#### Error: "Invalid email format for contact"
**Cause**: Contact field doesn't contain valid email.

**Examples**:
```yaml
# ❌ WRONG
contact: "data team"
contact: "data-team"
contact: "@company.com"

# ✅ CORRECT
contact: "data-team@company.com"
contact: "analytics@company.com"
```

---

### Scheduling Section Errors

#### Error: "Scheduler is required"
**Cause**: Missing scheduler field.

**Solution**:
```yaml
scheduling:
  scheduler: airflow  # ✅ Required
  schedule:
    cron: "0 2 * * *"
```

**Valid Schedulers**:
- `airflow`
- `databricks`
- `aws-step-functions`
- `azure-data-factory`
- `google-cloud-composer`

---

#### Error: "Invalid cron expression"
**Cause**: Malformed cron expression in schedule.

**Examples**:
```yaml
# ❌ WRONG
schedule:
  cron: "* * *"  # Missing fields
  cron: "0 25 * * *"  # Invalid hour (25)
  cron: "daily"  # Not a cron expression

# ✅ CORRECT
schedule:
  cron: "0 2 * * *"  # Daily at 2 AM
  cron: "0 */4 * * *"  # Every 4 hours
  cron: "0 0 * * 0"  # Weekly on Sunday
```

**Cron Format**: `minute hour day month day_of_week`

---

#### Error: "Timeout must be positive integer"
**Cause**: Invalid timeout value.

**Examples**:
```yaml
# ❌ WRONG
timeout: -1
timeout: "2 hours"
timeout: 0

# ✅ CORRECT
timeout: 3600  # 1 hour in seconds
timeout: 7200  # 2 hours
timeout: null  # No timeout (for streaming)
```

---

### Ingestion Section Errors

#### Error: "Ingestion type must be one of: snapshot, accumulation, consolidation, scd2"
**Cause**: Invalid or missing ingestion type.

**Solution**:
```yaml
ingestion:
  type: snapshot  # ✅ Valid types
  mode: full
```

**Type Selection Guide**:
- `snapshot`: Full data replacement
- `accumulation`: Append-only data
- `consolidation`: Multi-source merge
- `scd2`: Historical tracking

---

#### Error: "Ingestion mode must be: full or incremental"
**Cause**: Invalid mode value.

**Examples**:
```yaml
# ❌ WRONG
mode: partial
mode: delta
mode: append

# ✅ CORRECT
mode: full
mode: incremental
```

---

#### Error: "Incremental mode requires watermark column"
**Cause**: Using incremental mode without specifying watermark.

**Solution**:
```yaml
functional_ingestion:
  ingestion:
    type: accumulation
    mode: incremental
    watermark_column: modified_timestamp  # ✅ Required for incremental
```

---

### Technical Ingestion Errors

#### Error: "Source type not supported"
**Cause**: Invalid source type specified.

**Valid Source Types**:
- `sql-server`
- `postgresql`
- `mysql`
- `oracle`
- `s3`
- `azure-blob`
- `gcs`
- `kafka`
- `rest-api`
- `sftp`

**Example**:
```yaml
technical_ingestion:
  source:
    type: postgresql  # ✅ Valid type
    connection:
      host: db.example.com
      port: 5432
```

---

#### Error: "Missing required connection parameters"
**Cause**: Incomplete source connection configuration.

**SQL Server Example**:
```yaml
# ❌ INCOMPLETE
source:
  type: sql-server
  connection:
    host: db.example.com

# ✅ COMPLETE
source:
  type: sql-server
  connection:
    host: db.example.com
    port: 1433
    database: production
    schema: dbo
    authentication: iam
```

---

#### Error: "Invalid S3 bucket name"
**Cause**: S3 bucket name doesn't follow AWS naming rules.

**Rules**:
- 3-63 characters
- Lowercase letters, numbers, hyphens
- No underscores, spaces, or uppercase
- Must start with letter or number

**Examples**:
```yaml
# ❌ WRONG
bucket: My_Data_Bucket
bucket: data-bucket-
bucket: DATABUCKET

# ✅ CORRECT
bucket: company-data-lake
bucket: analytics-raw-data
bucket: prod-customer-data
```

---

### Functional Ingestion Errors

#### Error: "Validation rule references non-existent field"
**Cause**: Validation rule for field not in schema.

**Solution**:
```yaml
functional_ingestion:
  source:
    schema:
      customer_id: string
      email: string
      created_date: timestamp
  
  ingestion:
    validation_rules:
      - not_null: [customer_id, email]  # ✅ Fields exist in schema
      # ❌ WRONG: - not_null: [phone]  # Field not in schema
```

---

#### Error: "Invalid anonymization method"
**Cause**: Unsupported anonymization method specified.

**Valid Methods**:
- `hash` (sha256, md5)
- `mask` (partial masking)
- `tokenize` (token replacement)
- `generalize` (bucketing)
- `encrypt` (reversible encryption)

**Example**:
```yaml
anonymization:
  methods:
    email:
      type: hash  # ✅ Valid method
      algorithm: sha256
    
    phone:
      type: mask  # ✅ Valid method
      pattern: "XXX-XXX-{last4}"
```

---

## Cross-Field Validation Errors

### Error: "Snapshot type with incremental mode is inconsistent"
**Cause**: Logical inconsistency between type and mode.

**Explanation**: Snapshot ingestion typically uses full mode.

**Solution**:
```yaml
# ❌ INCONSISTENT
ingestion:
  type: snapshot
  mode: incremental  # Doesn't make sense

# ✅ CONSISTENT
ingestion:
  type: snapshot
  mode: full

# OR
ingestion:
  type: accumulation
  mode: incremental
```

---

### Error: "SCD2 requires effective and expiration date columns"
**Cause**: Missing required columns for SCD Type 2.

**Solution**:
```yaml
functional_ingestion:
  ingestion:
    type: scd2
    mode: incremental
    effective_date_column: valid_from  # ✅ Required
    expiration_date_column: valid_to   # ✅ Required
    current_flag_column: is_current    # ✅ Required
    business_keys: [customer_id]       # ✅ Required
```

---

### Error: "Consolidation requires multiple sources"
**Cause**: Consolidation type with single source.

**Solution**:
```yaml
technical_ingestion:
  source:
    type: multi-source
    sources:
      - name: crm
        type: s3
        bucket: crm-data
      
      - name: erp
        type: s3
        bucket: erp-data
      
      # ✅ Multiple sources for consolidation
```

---

## Data Quality Validation Errors

### Error: "Null value in required field"
**Runtime Error**: Data contains null in field marked as not_null.

**Prevention**:
```yaml
functional_ingestion:
  ingestion:
    validation_rules:
      - not_null: [customer_id, email, created_date]
    
    error_handling:
      on_validation_failure: quarantine
      quarantine_location: s3://errors/null-values/
```

---

### Error: "Duplicate values in unique field"
**Runtime Error**: Data contains duplicates in field marked as unique.

**Prevention**:
```yaml
functional_ingestion:
  ingestion:
    validation_rules:
      - unique: [customer_id]
      - unique_combination: [email, account_id]
    
    deduplication:
      enabled: true
      strategy: keep_latest
      sort_column: modified_timestamp
```

---

### Error: "Value out of range"
**Runtime Error**: Data value outside defined range.

**Prevention**:
```yaml
functional_ingestion:
  ingestion:
    validation_rules:
      - range:
          age: [0, 120]
          order_amount: [0, 1000000]
          temperature: [-50, 150]
    
    error_handling:
      on_range_violation: alert_and_skip
```

---

### Error: "Regex pattern mismatch"
**Runtime Error**: Data doesn't match expected pattern.

**Prevention**:
```yaml
functional_ingestion:
  ingestion:
    validation_rules:
      - regex:
          email: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"
          phone: "^\\+?[1-9]\\d{1,14}$"
          zip_code: "^\\d{5}(-\\d{4})?$"
    
    error_handling:
      on_pattern_mismatch: quarantine
```

---

## Dependency Errors

### Error: "Circular dependency detected"
**Cause**: Contract depends on itself directly or indirectly.

**Example**:
```yaml
# ❌ CIRCULAR DEPENDENCY
# Contract A depends on B
# Contract B depends on C
# Contract C depends on A  # ← Circular!

# ✅ CORRECT - Linear dependency
# Contract A depends on B
# Contract B depends on C
# Contract C has no dependencies
```

---

### Error: "Dependency contract not found"
**Cause**: Referenced contract doesn't exist.

**Solution**:
```yaml
scheduling:
  dependencies:
    in:
      - contract_id: upstream-contract-v1  # ✅ Must exist
        condition: success
```

**Verification**: Ensure all referenced contracts are deployed.

---

## Performance Issues

### Warning: "Large dataset without partitioning"
**Cause**: Target has no partitioning strategy for large data.

**Solution**:
```yaml
technical_ingestion:
  target:
    type: s3
    bucket: data-lake
    prefix: customers/
    partitioning:  # ✅ Add partitioning
      columns: [year, month, day]
      strategy: hive
```

---

### Warning: "Full mode on large dataset"
**Cause**: Using full mode for dataset >1GB.

**Solution**:
```yaml
# ❌ INEFFICIENT for large data
ingestion:
  type: snapshot
  mode: full

# ✅ EFFICIENT for large data
ingestion:
  type: accumulation
  mode: incremental
  watermark_column: modified_timestamp
```

---

### Warning: "No compression specified"
**Cause**: Target format without compression.

**Solution**:
```yaml
technical_ingestion:
  target:
    format: parquet
    compression: snappy  # ✅ Add compression
    # Options: snappy, gzip, lzo, zstd
```

---

## Security Errors

### Error: "PII field without anonymization"
**Cause**: Sensitive data field not anonymized.

**Solution**:
```yaml
functional_ingestion:
  anonymization:
    enabled: true
    methods:
      email:
        type: hash
        algorithm: sha256
      ssn:
        type: tokenize
        token_service: vault
      credit_card:
        type: mask
        pattern: "XXXX-XXXX-XXXX-{last4}"
```

---

### Error: "Credentials in plain text"
**Cause**: Sensitive credentials not using secrets manager.

**Solution**:
```yaml
# ❌ WRONG - Plain text
source:
  connection:
    username: admin
    password: MyPassword123

# ✅ CORRECT - Secrets manager
source:
  connection:
    username: ${SECRET:db_username}
    password: ${SECRET:db_password}
    # Or use IAM authentication
    authentication: iam
```

---

## Troubleshooting Checklist

### Before Deployment
- [ ] All required fields present
- [ ] Field types match specification
- [ ] Cron expressions valid
- [ ] Source connection testable
- [ ] Target permissions configured
- [ ] Validation rules appropriate
- [ ] Anonymization for PII
- [ ] Dependencies exist
- [ ] No circular dependencies

### After Deployment
- [ ] First run successful
- [ ] Data quality metrics acceptable
- [ ] Performance within SLA
- [ ] Monitoring alerts configured
- [ ] Error handling working
- [ ] Logs accessible

### Common Fixes

**Issue**: Contract fails validation
**Fix**: Run validation tool, fix errors one by one

**Issue**: Pipeline timeout
**Fix**: Increase timeout or optimize query

**Issue**: Data quality failures
**Fix**: Review validation rules, check source data

**Issue**: Permission denied
**Fix**: Verify IAM roles and policies

**Issue**: Slow performance
**Fix**: Add partitioning, compression, or switch to incremental

---

## Validation Tools

### CLI Validation
```bash
# Validate contract before deployment
odcs-cli validate contract.yaml

# Validate with verbose output
odcs-cli validate contract.yaml --verbose

# Validate against specific version
odcs-cli validate contract.yaml --spec-version 1.0.0
```

### Python Validation
```python
from odcs_agent.models import DataContractValidator

# Load and validate contract
validator = DataContractValidator.from_yaml("contract.yaml")
result = validator.validate_full()

if result.is_valid:
    print("✅ Contract is valid")
else:
    for error in result.errors:
        print(f"❌ {error.field}: {error.message}")
```

---

## Best Practices

1. **Validate early and often** - Catch errors before deployment
2. **Use descriptive error messages** - Help future maintainers
3. **Implement data quality rules** - Catch bad data at ingestion
4. **Monitor validation metrics** - Track data quality over time
5. **Document validation logic** - Explain why rules exist
6. **Test with production-like data** - Avoid surprises
7. **Version your contracts** - Track changes over time
8. **Use CI/CD validation** - Automate quality checks
9. **Review validation failures** - Learn from errors
10. **Keep validation rules simple** - Complex rules are hard to maintain
