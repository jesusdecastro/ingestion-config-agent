# ODCS Metadata Section - Complete Guide

## Overview

The metadata section is the **identity card** of your DataContract. It contains essential information that uniquely identifies your contract and defines its lifecycle management.

## Required Fields

### api_version
**Purpose**: Specifies which version of the ODCS specification this contract follows.

**Format**: Semantic versioning (major.minor.patch)

**Common Values**:
- `1.0.0` - Original ODCS specification
- `2.0.0` - Enhanced with streaming support
- `2.1.0` - Added anonymization features

**Example**:
```yaml
api_version: "1.0.0"
```

**Best Practice**: Always use the latest stable version unless you have specific compatibility requirements.

---

### kind
**Purpose**: Identifies the type of contract document.

**Value**: Must always be `"DataContract"` for ODCS contracts (string with quotes).

**Pydantic Type**: `str` (required)

**Example**:
```yaml
kind: "DataContract"
```

**Why it matters**: This field allows systems to distinguish ODCS DataContracts from other contract types in multi-contract environments.

**Common Mistake**: Using `kind: DataContract` without quotes will cause validation errors in some parsers.

---

### id
**Purpose**: Unique identifier for this specific DataContract across your organization.

**Format**: 
- Lowercase letters, numbers, hyphens, underscores
- No spaces or special characters
- Should be descriptive and meaningful

**Naming Patterns**:
- `{source}_{entity}_{version}` → `salesforce_customers_v1`
- `{domain}_{dataset}` → `finance_transactions`
- `{team}_{purpose}` → `analytics_user_behavior`

**Examples**:
```yaml
# E-commerce customer data
id: "ecommerce_customer_orders"

# Financial reporting
id: "finance_daily_transactions_v2"

# Healthcare patient records
id: "healthcare_patient_demographics"
```

**Common Mistakes**:
- ❌ Using spaces: `"customer orders"` 
- ❌ Too generic: `"data"`, `"contract1"`
- ❌ Including dates: `"orders_2024_01_15"` (use versioning instead)

**Best Practice**: Include the data domain and entity name. Add version suffix if you plan to iterate.

---

### version
**Purpose**: Tracks the evolution of this specific contract over time.

**Format**: Semantic versioning (major.minor.patch)
- **Major**: Breaking changes (schema changes, removed fields)
- **Minor**: New features (added fields, new validations)
- **Patch**: Bug fixes, documentation updates

**Examples**:
```yaml
# Initial release
version: "1.0.0"

# Added new optional fields
version: "1.1.0"

# Changed required fields (breaking)
version: "2.0.0"

# Fixed validation rules
version: "2.0.1"
```

**Version Lifecycle**:
1. Start with `1.0.0` for production-ready contracts
2. Use `0.x.x` for experimental/draft contracts
3. Increment major version when making breaking changes
4. Document changes in contract description or changelog

---

### status
**Purpose**: Indicates the current lifecycle stage of the contract.

**Valid Values**:
- `draft` - Under development, not yet in production
- `active` - Currently in use in production
- `deprecated` - Being phased out, use newer version
- `retired` - No longer in use, kept for historical reference

**Lifecycle Flow**:
```
draft → active → deprecated → retired
```

**Examples**:
```yaml
# New contract being developed
status: "draft"

# Production contract
status: "active"

# Old version being replaced
status: "deprecated"
```

**Best Practice**: 
- Start all new contracts as `draft`
- Move to `active` only after thorough testing
- Mark as `deprecated` before removing (give users time to migrate)
- Never delete contracts, mark as `retired` instead

---

### owner
**Purpose**: Identifies the team or individual responsible for maintaining this contract.

**Format**: Team name or email identifier

**Examples**:
```yaml
# Team-based ownership
owner: "data-engineering-team"
owner: "customer-analytics"
owner: "finance-data-ops"

# Individual ownership (small teams)
owner: "john.doe@company.com"
```

**Best Practice**: Use team names rather than individuals to avoid single points of failure.

---

### contact
**Purpose**: Primary contact point for questions, issues, or support related to this contract.

**Format**: Valid email address

**Examples**:
```yaml
# Team email
contact: "data-engineering@company.com"

# Shared inbox
contact: "data-support@company.com"

# Slack-integrated email
contact: "data-team-alerts@company.slack.com"
```

**Best Practice**: Use a monitored team email or distribution list, not personal emails.

---

## Optional Fields

### description
**Purpose**: Human-readable explanation of what this contract does and why it exists.

**Format**: 1-3 sentences describing purpose, scope, and use cases.

**Examples**:
```yaml
description: "Daily ingestion of customer order data from Salesforce to Snowflake for analytics and reporting. Includes order details, customer information, and payment status."

description: "Real-time streaming of user clickstream events from web application to data lake for behavioral analysis and personalization."

description: "Weekly batch processing of financial transactions for regulatory compliance reporting. Includes anonymization of sensitive customer data."
```

**Best Practice**: Answer these questions:
- What data does this contract handle?
- Where does it come from and where does it go?
- What is it used for?

---

### tags
**Purpose**: Categorization labels for discovery, filtering, and organization.

**Format**: List of lowercase strings

**Common Tag Categories**:
- **Domain**: `finance`, `marketing`, `operations`, `customer`
- **Data Type**: `transactional`, `analytical`, `master-data`, `reference`
- **Sensitivity**: `pii`, `confidential`, `public`, `internal`
- **Frequency**: `real-time`, `batch`, `daily`, `weekly`
- **Compliance**: `gdpr`, `hipaa`, `sox`, `pci-dss`

**Examples**:
```yaml
# E-commerce order data
tags:
  - "ecommerce"
  - "transactional"
  - "daily"
  - "pii"
  - "customer-facing"

# Financial reporting
tags:
  - "finance"
  - "regulatory"
  - "sox-compliant"
  - "monthly"
  - "confidential"

# Marketing analytics
tags:
  - "marketing"
  - "analytical"
  - "real-time"
  - "customer-insights"
```

**Best Practice**: Use 3-7 tags that cover domain, sensitivity, and frequency.

---

## Complete Examples

### Example 1: E-commerce Customer Orders
```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "ecommerce_customer_orders_v1"
  version: "1.2.0"
  status: "active"
  description: "Daily batch ingestion of customer orders from Shopify to Snowflake for sales analytics and inventory management."
  tags:
    - "ecommerce"
    - "transactional"
    - "daily"
    - "customer"
    - "sales"
  owner: "ecommerce-data-team"
  contact: "ecommerce-data@company.com"
```

### Example 2: Healthcare Patient Data
```yaml
metadata:
  api_version: "2.1.0"
  kind: "DataContract"
  id: "healthcare_patient_demographics"
  version: "3.0.0"
  status: "active"
  description: "HIPAA-compliant ingestion of patient demographic data with anonymization for research purposes."
  tags:
    - "healthcare"
    - "pii"
    - "hipaa"
    - "anonymized"
    - "research"
  owner: "clinical-data-team"
  contact: "clinical-data-privacy@hospital.com"
```

### Example 3: Financial Transactions
```yaml
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "finance_daily_transactions"
  version: "2.5.1"
  status: "active"
  description: "Daily processing of financial transactions for regulatory reporting and fraud detection."
  tags:
    - "finance"
    - "sox-compliant"
    - "daily"
    - "fraud-detection"
    - "regulatory"
  owner: "finance-data-ops"
  contact: "finops-data@company.com"
```

---

## Common Patterns by Industry

### Finance
- **ID Pattern**: `finance_{entity}_{frequency}`
- **Required Tags**: Compliance tags (`sox`, `basel-iii`, `mifid`)
- **Status**: Strict lifecycle management (draft → active only after audit)

### Healthcare
- **ID Pattern**: `healthcare_{entity}_{purpose}`
- **Required Tags**: `hipaa`, `phi`, `anonymized` (if applicable)
- **Description**: Must mention compliance and data handling

### Retail/E-commerce
- **ID Pattern**: `{domain}_{entity}_v{n}`
- **Common Tags**: `customer`, `transactional`, `pii`
- **Version**: Frequent iterations (use semantic versioning)

### Manufacturing
- **ID Pattern**: `{facility}_{process}_{metric}`
- **Common Tags**: `iot`, `real-time`, `operational`
- **Owner**: Often facility-specific teams

---

## Validation Rules

### Required Field Validation
All required fields must be present and non-empty:
- `api_version`, `kind`, `id`, `version`, `status`, `owner`, `contact`

### Format Validation
- **api_version**: Must match semantic versioning pattern
- **kind**: Must be exactly `"DataContract"`
- **id**: Lowercase alphanumeric with hyphens/underscores only
- **version**: Must match semantic versioning pattern
- **status**: Must be one of: `draft`, `active`, `deprecated`, `retired`
- **contact**: Must be valid email format

### Business Rule Validation
- **Unique ID**: Contract ID must be unique within organization
- **Version Progression**: New versions should increment logically
- **Status Transitions**: Follow lifecycle (can't go from `retired` to `active`)

---

## Troubleshooting

### "Contract ID already exists"
**Solution**: Choose a more specific ID or add version suffix
```yaml
# Instead of:
id: "customer_data"

# Use:
id: "salesforce_customer_data_v2"
```

### "Invalid version format"
**Solution**: Use semantic versioning (major.minor.patch)
```yaml
# ❌ Wrong:
version: "1.0"
version: "v1.2.0"

# ✅ Correct:
version: "1.0.0"
version: "1.2.0"
```

### "Status transition not allowed"
**Solution**: Follow lifecycle progression
```yaml
# ❌ Wrong: retired → active
# ✅ Correct: draft → active → deprecated → retired
```

---

## Related Sections
- **Scheduling**: Uses `metadata.id` for job identification
- **Technical Ingestion**: References `metadata.owner` for access control
- **Functional Ingestion**: Uses `metadata.tags` for data classification
