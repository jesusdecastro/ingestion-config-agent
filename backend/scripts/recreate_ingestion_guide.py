"""Recreate ingestion_complete_guide.md with full content."""

from pathlib import Path

CONTENT = """# ODCS Ingestion Configuration - Complete Guide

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
"""

if __name__ == "__main__":
    file_path = Path("data/knowledge_base/documentation/ingestion_complete_guide.md")
    file_path.write_text(CONTENT, encoding="utf-8")
    print(f"Created {file_path} ({file_path.stat().st_size} bytes)")
