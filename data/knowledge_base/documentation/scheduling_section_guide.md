# ODCS Scheduling Section - Complete Guide

## Overview

The scheduling section defines **when and how** your data pipeline executes. It controls timing, dependencies, timeouts, and execution windows to ensure reliable and efficient data processing.

## Required Fields

### scheduler
**Purpose**: Specifies which orchestration tool manages the execution of this DataContract.

**Common Orchestrators**:
- `airflow` - Apache Airflow (most common)
- `databricks` - Databricks Workflows
- `aws-step-functions` - AWS Step Functions
- `azure-data-factory` - Azure Data Factory
- `prefect` - Prefect workflow engine
- `dagster` - Dagster orchestrator

**Examples**:
```yaml
# Apache Airflow
scheduler: "airflow"

# Databricks Workflows
scheduler: "databricks"

# AWS Step Functions
scheduler: "aws-step-functions"
```

**Selection Criteria**:
- **Airflow**: Best for complex DAGs, Python-based workflows
- **Databricks**: Best for Spark-heavy workloads
- **Step Functions**: Best for AWS-native serverless workflows
- **Azure Data Factory**: Best for Azure-native data integration

---

### schedule
**Purpose**: Defines the frequency and timing of pipeline execution.

**Pydantic Type**: `dict[str, Any]` (required)

**Format**: Dictionary with scheduling parameters

**Common Patterns**:

#### Cron-based Scheduling
```yaml
# Daily at 2 AM
schedule:
  cron: "0 2 * * *"
  timezone: "UTC"

# Every hour
schedule:
  cron: "0 * * * *"
  timezone: "UTC"

# Every 15 minutes
schedule:
  cron: "*/15 * * * *"
  timezone: "UTC"

# Weekly on Monday at 3 AM
schedule:
  cron: "0 3 * * 1"
  timezone: "America/New_York"

# Monthly on 1st at midnight
schedule:
  cron: "0 0 1 * *"
  timezone: "UTC"
```

**Note**: Always include `timezone` in the schedule dictionary for clarity.

#### Interval-based Scheduling
```yaml
# Every 30 minutes
schedule:
  interval: "30m"

# Every 2 hours
schedule:
  interval: "2h"

# Daily
schedule:
  interval: "1d"
```

#### Event-driven Scheduling
```yaml
# Triggered by file arrival
schedule:
  trigger: "file_arrival"
  path: "s3://bucket/incoming/"

# Triggered by upstream completion
schedule:
  trigger: "upstream_complete"
  upstream_job: "customer_data_ingestion"
```

**Cron Expression Guide**:
```
┌───────────── minute (0 - 59)
│ ┌───────────── hour (0 - 23)
│ │ ┌───────────── day of month (1 - 31)
│ │ │ ┌───────────── month (1 - 12)
│ │ │ │ ┌───────────── day of week (0 - 6) (Sunday=0)
│ │ │ │ │
* * * * *
```

**Common Cron Patterns**:
- `0 2 * * *` - Daily at 2 AM
- `0 */6 * * *` - Every 6 hours
- `0 0 * * 0` - Weekly on Sunday at midnight
- `0 0 1 * *` - Monthly on the 1st at midnight
- `0 9-17 * * 1-5` - Hourly during business hours (9 AM-5 PM, Mon-Fri)

---

## Optional Fields

### timeout
**Purpose**: Maximum time (in seconds) the pipeline is allowed to run before being terminated.

**Format**: Integer (seconds)

**Examples**:
```yaml
# 1 hour timeout
timeout: 3600

# 4 hours timeout
timeout: 14400

# 30 minutes timeout
timeout: 1800
```

**Timeout Guidelines by Data Volume**:
- **Small datasets (<1GB)**: 1800-3600 seconds (30 min - 1 hour)
- **Medium datasets (1-10GB)**: 3600-7200 seconds (1-2 hours)
- **Large datasets (>10GB)**: 7200-14400 seconds (2-4 hours)
- **Very large datasets (>100GB)**: 14400+ seconds (4+ hours)

**Best Practice**: Set timeout to 2-3x your average execution time to handle occasional slowdowns without false alarms.

---

### dependencies
**Purpose**: Defines relationships with other pipelines or data sources.

**Format**: Dictionary with IN and OUT conditions

**Dependency Types**:

#### Upstream Dependencies (IN)
```yaml
dependencies:
  in:
    - job: "customer_master_data"
      status: "success"
    - job: "product_catalog"
      status: "success"
```

#### Downstream Notifications (OUT)
```yaml
dependencies:
  out:
    - job: "analytics_aggregation"
      trigger: "on_success"
    - job: "data_quality_check"
      trigger: "always"
```

#### Data Dependencies
```yaml
dependencies:
  data:
    - dataset: "raw.customers"
      freshness: "24h"
    - dataset: "raw.orders"
      freshness: "1h"
```

**Complete Example**:
```yaml
dependencies:
  in:
    # Wait for upstream jobs
    - job: "extract_salesforce_data"
      status: "success"
    - job: "extract_payment_data"
      status: "success"
  out:
    # Trigger downstream jobs
    - job: "customer_360_view"
      trigger: "on_success"
    - job: "alert_data_team"
      trigger: "on_failure"
  data:
    # Check data freshness
    - dataset: "raw.customers"
      freshness: "24h"
      required: true
```

---

### execution_window
**Purpose**: Restricts when the pipeline can execute (for resource optimization or compliance).

**Format**: Dictionary with time window specifications

**Examples**:

#### Business Hours Only
```yaml
execution_window:
  start_time: "09:00"
  end_time: "17:00"
  timezone: "America/New_York"
  days: ["monday", "tuesday", "wednesday", "thursday", "friday"]
```

#### Off-Peak Hours
```yaml
execution_window:
  start_time: "22:00"
  end_time: "06:00"
  timezone: "UTC"
  days: ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
```

#### Weekend Batch Processing
```yaml
execution_window:
  days: ["saturday", "sunday"]
  timezone: "America/Los_Angeles"
```

**Use Cases**:
- **Resource Optimization**: Run heavy workloads during off-peak hours
- **Compliance**: Restrict processing to business hours for audit trails
- **Cost Savings**: Schedule compute-intensive jobs when cloud costs are lower
- **Data Availability**: Align with source system maintenance windows

---

## Complete Examples

### Example 1: Daily Batch Processing
```yaml
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"  # Daily at 2 AM
  timeout: 7200  # 2 hours
  dependencies:
    in:
      - job: "extract_source_data"
        status: "success"
    out:
      - job: "data_quality_validation"
        trigger: "on_success"
  execution_window:
    start_time: "00:00"
    end_time: "06:00"
    timezone: "UTC"
```

### Example 2: Real-time Streaming
```yaml
scheduling:
  scheduler: "databricks"
  schedule:
    trigger: "continuous"
    checkpoint_interval: "5m"
  timeout: null  # No timeout for streaming
  dependencies:
    data:
      - dataset: "kafka.user_events"
        lag_threshold: "1m"
```

### Example 3: Hourly Incremental Load
```yaml
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 * * * *"  # Every hour
  timeout: 1800  # 30 minutes
  dependencies:
    in:
      - job: "source_system_sync"
        status: "success"
    data:
      - dataset: "raw.transactions"
        freshness: "1h"
        required: true
```

### Example 4: Weekly Aggregation
```yaml
scheduling:
  scheduler: "aws-step-functions"
  schedule:
    cron: "0 3 * * 1"  # Monday at 3 AM
  timeout: 14400  # 4 hours
  dependencies:
    in:
      - job: "daily_sales_data"
        status: "success"
      - job: "daily_inventory_data"
        status: "success"
    out:
      - job: "weekly_report_generation"
        trigger: "on_success"
      - job: "send_executive_summary"
        trigger: "on_success"
```

---

## Common Patterns by Use Case

### Batch Processing (Daily)
```yaml
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 2 * * *"
  timeout: 7200
  execution_window:
    start_time: "00:00"
    end_time: "06:00"
    timezone: "UTC"
```

### Real-time Streaming
```yaml
scheduling:
  scheduler: "databricks"
  schedule:
    trigger: "continuous"
    checkpoint_interval: "5m"
  timeout: null
```

### Incremental Hourly
```yaml
scheduling:
  scheduler: "airflow"
  schedule:
    cron: "0 * * * *"
  timeout: 1800
  dependencies:
    data:
      - dataset: "source_table"
        freshness: "1h"
```

### Event-driven
```yaml
scheduling:
  scheduler: "aws-step-functions"
  schedule:
    trigger: "s3_file_arrival"
    path: "s3://bucket/incoming/"
  timeout: 3600
```

---

## Scheduling Best Practices

### 1. Choose Appropriate Frequency
- **Real-time**: Use streaming for latency-sensitive data
- **Hourly**: Good for operational dashboards
- **Daily**: Standard for most analytics workloads
- **Weekly/Monthly**: Suitable for aggregations and reports

### 2. Set Realistic Timeouts
```yaml
# ❌ Too short - will fail on normal variations
timeout: 300  # 5 minutes for 10GB dataset

# ✅ Appropriate - allows for variations
timeout: 7200  # 2 hours for 10GB dataset
```

### 3. Define Clear Dependencies
```yaml
# ✅ Explicit dependencies prevent race conditions
dependencies:
  in:
    - job: "extract_customers"
      status: "success"
    - job: "extract_orders"
      status: "success"
```

### 4. Use Execution Windows Wisely
```yaml
# ✅ Run heavy workloads during off-peak hours
execution_window:
  start_time: "22:00"
  end_time: "06:00"
  timezone: "UTC"
```

### 5. Consider Timezone Implications
```yaml
# ✅ Always specify timezone explicitly
schedule:
  cron: "0 2 * * *"
  timezone: "America/New_York"  # Explicit timezone
```

---

## Troubleshooting

### "Pipeline times out frequently"
**Solutions**:
1. Increase timeout value
2. Optimize query performance
3. Add incremental processing
4. Partition large datasets

```yaml
# Before:
timeout: 1800  # 30 minutes

# After:
timeout: 7200  # 2 hours
```

### "Dependency failures"
**Solutions**:
1. Verify upstream job names
2. Check job completion status
3. Add retry logic
4. Implement fallback mechanisms

```yaml
dependencies:
  in:
    - job: "upstream_job"
      status: "success"
      retry_count: 3
      retry_delay: 300
```

### "Execution window conflicts"
**Solutions**:
1. Adjust execution window
2. Stagger job start times
3. Increase resource allocation

```yaml
# Stagger jobs to avoid conflicts
execution_window:
  start_time: "02:00"  # Job 1
  # vs
  start_time: "03:00"  # Job 2
```

### "Cron expression not working"
**Solutions**:
1. Validate cron syntax
2. Check timezone settings
3. Test with cron expression validator

```yaml
# ❌ Wrong: Invalid cron
schedule:
  cron: "0 2 * *"  # Missing day of week

# ✅ Correct:
schedule:
  cron: "0 2 * * *"  # Complete expression
```

---

## Integration with Other Sections

### Metadata Integration
- Uses `metadata.id` for job identification
- References `metadata.owner` for alerting
- Checks `metadata.status` before execution

### Technical Ingestion Integration
- Coordinates with source system availability
- Aligns with source system maintenance windows
- Manages connection pool resources

### Functional Ingestion Integration
- Determines ingestion mode timing (full vs incremental)
- Coordinates with data quality checks
- Manages anonymization processing windows

---

## Validation Rules

### Required Field Validation
- `scheduler` must be specified
- `schedule` must contain valid scheduling parameters

### Format Validation
- Cron expressions must be valid 5-field format
- Timeout must be positive integer
- Timezone must be valid IANA timezone

### Business Rule Validation
- Execution window must not conflict with dependencies
- Timeout should be reasonable for data volume
- Dependencies must reference existing jobs
