"""
Sample data for ODCS Agent storage system.

Provides sample templates and DataContracts for testing and demonstration.
"""

from datetime import datetime
from typing import List
import uuid

from ..models.odcs_models import (
    DataContract,
    ContractMetadata,
    SchedulingConfig,
    TechnicalIngestion,
    FunctionalIngestion
)
from ..models.system_models import Template


def create_sample_templates() -> List[Template]:
    """Create sample templates for different industries and use cases."""
    
    templates = []
    
    # Finance - Risk Reporting Template
    finance_risk_template = Template(
        id="finance_risk_reporting",
        name="Finance Risk Reporting",
        description="Template for financial risk data ingestion and reporting",
        category="finance",
        industry="finance",
        use_case="risk_reporting",
        created_by="system",
        created_at=datetime.now().isoformat(),
        template_data={
            "metadata": {
                "api_version": "v1.0",
                "kind": "DataContract",
                "id": "risk_data_contract",
                "version": "1.0.0",
                "status": "active",
                "description": "Risk data ingestion for regulatory reporting",
                "tags": ["finance", "risk", "regulatory"],
                "owner": "risk-team",
                "contact": "risk-team@company.com"
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": {
                    "frequency": "daily",
                    "time": "02:00"
                },
                "timeout": 3600,
                "dependencies": {
                    "upstream": ["market_data_ingestion"],
                    "downstream": ["risk_calculation"]
                }
            },
            "technical_ingestion": {
                "environment": {
                    "cluster": "risk-cluster",
                    "runtime": "databricks-runtime-11.3"
                },
                "source": {
                    "type": "sql_server",
                    "connection": "risk_db_connection",
                    "database": "RiskDB",
                    "schema": "dbo"
                },
                "target": {
                    "type": "delta_lake",
                    "path": "s3://risk-data-lake/raw/",
                    "format": "delta"
                }
            },
            "functional_ingestion": {
                "environment": {
                    "cluster": "analytics-cluster"
                },
                "ingestion": {
                    "type": "snapshot",
                    "mode": "full"
                },
                "source": {
                    "tables": ["positions", "trades", "market_data"]
                },
                "target": {
                    "database": "risk_analytics",
                    "schema": "curated"
                },
                "anonymization": {
                    "enabled": True,
                    "fields": {
                        "customer_id": "hash",
                        "account_number": "mask"
                    }
                }
            }
        }
    )
    templates.append(finance_risk_template)
    
    # Healthcare - Patient Analytics Template
    healthcare_template = Template(
        id="healthcare_patient_analytics",
        name="Healthcare Patient Analytics",
        description="Template for patient data analytics with privacy protection",
        category="healthcare",
        industry="healthcare", 
        use_case="patient_analytics",
        created_by="system",
        created_at=datetime.now().isoformat(),
        template_data={
            "metadata": {
                "api_version": "v1.0",
                "kind": "DataContract",
                "id": "patient_analytics_contract",
                "version": "1.0.0",
                "status": "active",
                "description": "Patient data ingestion for analytics with HIPAA compliance",
                "tags": ["healthcare", "patient", "analytics", "hipaa"],
                "owner": "data-engineering",
                "contact": "data-eng@hospital.com"
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": {
                    "frequency": "hourly"
                },
                "timeout": 1800,
                "execution_window": {
                    "start": "06:00",
                    "end": "22:00"
                }
            },
            "technical_ingestion": {
                "environment": {
                    "cluster": "healthcare-secure-cluster",
                    "runtime": "databricks-runtime-11.3"
                },
                "source": {
                    "type": "hl7_fhir",
                    "endpoint": "https://fhir.hospital.com/api",
                    "authentication": "oauth2"
                },
                "target": {
                    "type": "delta_lake",
                    "path": "s3://healthcare-data-lake/raw/",
                    "encryption": "sse-kms"
                }
            },
            "functional_ingestion": {
                "environment": {
                    "cluster": "analytics-cluster"
                },
                "ingestion": {
                    "type": "accumulation",
                    "mode": "incremental"
                },
                "source": {
                    "resources": ["Patient", "Observation", "Encounter"]
                },
                "target": {
                    "database": "patient_analytics",
                    "schema": "curated"
                },
                "anonymization": {
                    "enabled": True,
                    "fields": {
                        "patient_id": "hash",
                        "ssn": "mask",
                        "name": "mask",
                        "address": "mask"
                    }
                }
            }
        }
    )
    templates.append(healthcare_template)
    
    # Retail - Customer Behavior Template
    retail_template = Template(
        id="retail_customer_behavior",
        name="Retail Customer Behavior",
        description="Template for retail customer behavior analysis",
        category="retail",
        industry="retail",
        use_case="customer_analytics",
        created_by="system",
        created_at=datetime.now().isoformat(),
        template_data={
            "metadata": {
                "api_version": "v1.0",
                "kind": "DataContract",
                "id": "customer_behavior_contract",
                "version": "1.0.0",
                "status": "active",
                "description": "Customer behavior data for personalization and analytics",
                "tags": ["retail", "customer", "behavior", "analytics"],
                "owner": "analytics-team",
                "contact": "analytics@retailer.com"
            },
            "scheduling": {
                "scheduler": "databricks_jobs",
                "schedule": {
                    "frequency": "daily",
                    "time": "01:00"
                },
                "timeout": 7200
            },
            "technical_ingestion": {
                "environment": {
                    "cluster": "retail-analytics-cluster",
                    "runtime": "databricks-runtime-12.2"
                },
                "source": {
                    "type": "kafka",
                    "brokers": ["kafka1.retail.com:9092", "kafka2.retail.com:9092"],
                    "topics": ["customer_events", "purchase_events"]
                },
                "target": {
                    "type": "delta_lake",
                    "path": "s3://retail-data-lake/streaming/",
                    "checkpoint_location": "s3://retail-data-lake/checkpoints/"
                }
            },
            "functional_ingestion": {
                "environment": {
                    "cluster": "analytics-cluster"
                },
                "ingestion": {
                    "type": "consolidation",
                    "mode": "incremental"
                },
                "source": {
                    "streams": ["customer_events", "purchase_events", "web_analytics"]
                },
                "target": {
                    "database": "customer_analytics",
                    "schema": "gold"
                },
                "anonymization": {
                    "enabled": True,
                    "fields": {
                        "email": "hash",
                        "phone": "mask",
                        "ip_address": "hash"
                    }
                }
            }
        }
    )
    templates.append(retail_template)
    
    # Manufacturing - IoT Sensor Data Template
    manufacturing_template = Template(
        id="manufacturing_iot_sensors",
        name="Manufacturing IoT Sensors",
        description="Template for IoT sensor data ingestion in manufacturing",
        category="manufacturing",
        industry="manufacturing",
        use_case="iot_analytics",
        created_by="system",
        created_at=datetime.now().isoformat(),
        template_data={
            "metadata": {
                "api_version": "v1.0",
                "kind": "DataContract",
                "id": "iot_sensor_contract",
                "version": "1.0.0",
                "status": "active",
                "description": "IoT sensor data ingestion for predictive maintenance",
                "tags": ["manufacturing", "iot", "sensors", "predictive_maintenance"],
                "owner": "operations-team",
                "contact": "operations@manufacturer.com"
            },
            "scheduling": {
                "scheduler": "kubernetes_jobs",
                "schedule": {
                    "frequency": "continuous"
                },
                "timeout": null
            },
            "technical_ingestion": {
                "environment": {
                    "cluster": "iot-streaming-cluster",
                    "runtime": "databricks-runtime-12.2"
                },
                "source": {
                    "type": "mqtt",
                    "broker": "mqtt.factory.com:1883",
                    "topics": ["sensors/temperature", "sensors/vibration", "sensors/pressure"]
                },
                "target": {
                    "type": "delta_lake",
                    "path": "s3://manufacturing-data-lake/iot/",
                    "partitioning": ["date", "sensor_type"]
                }
            },
            "functional_ingestion": {
                "environment": {
                    "cluster": "analytics-cluster"
                },
                "ingestion": {
                    "type": "accumulation",
                    "mode": "incremental"
                },
                "source": {
                    "sensors": ["temperature", "vibration", "pressure", "humidity"]
                },
                "target": {
                    "database": "manufacturing_analytics",
                    "schema": "processed"
                }
            }
        }
    )
    templates.append(manufacturing_template)
    
    return templates


def create_sample_datacontracts() -> List[DataContract]:
    """Create sample DataContracts for testing."""
    
    contracts = []
    
    # Sample Finance Contract
    finance_contract = DataContract(
        metadata=ContractMetadata(
            api_version="v1.0",
            kind="DataContract",
            id="sample_finance_contract",
            version="1.0.0",
            status="active",
            description="Sample finance data contract for testing",
            tags=["finance", "sample", "testing"],
            owner="finance-team",
            contact="finance@company.com"
        ),
        scheduling=SchedulingConfig(
            scheduler="airflow",
            schedule={"frequency": "daily", "time": "02:00"},
            timeout=3600,
            dependencies={"upstream": ["market_data"], "downstream": ["reporting"]}
        ),
        technical_ingestion=TechnicalIngestion(
            environment={"cluster": "finance-cluster", "runtime": "databricks-runtime-11.3"},
            source={"type": "sql_server", "database": "FinanceDB", "schema": "dbo"},
            target={"type": "delta_lake", "path": "s3://finance-lake/raw/"}
        ),
        functional_ingestion=FunctionalIngestion(
            environment={"cluster": "analytics-cluster"},
            ingestion={"type": "snapshot", "mode": "full"},
            source={"tables": ["transactions", "accounts"]},
            target={"database": "finance_analytics", "schema": "curated"},
            anonymization={"enabled": True, "fields": {"account_id": "hash"}}
        )
    )
    contracts.append(finance_contract)
    
    return contracts


def create_sample_knowledge_base_documents() -> List[dict]:
    """Create sample knowledge base documents."""
    
    documents = []
    
    # ODCS Overview Document
    odcs_overview = {
        "document_id": "odcs_overview",
        "content": """
# Open Data Contract Standard (ODCS) Overview

The Open Data Contract Standard (ODCS) is a specification for defining data contracts
that describe data products and their ingestion processes.

## Key Sections

### Metadata
Contains basic information about the contract including:
- API version and contract type
- Unique identifier and version
- Status and description
- Owner and contact information
- Classification tags

### Scheduling
Defines how and when the data ingestion should run:
- Orchestration tool (Airflow, Databricks Jobs, etc.)
- Schedule frequency and timing
- Timeout and execution windows
- Dependencies on other processes

### Technical Ingestion
Specifies the technical details of data extraction:
- Source system connection parameters
- Target storage configuration
- Environment and cluster settings
- Authentication and security

### Functional Ingestion
Describes the business logic of data processing:
- Ingestion type (snapshot, accumulation, consolidation)
- Processing mode (full, incremental)
- Data transformation rules
- Anonymization and privacy settings

## Best Practices

1. Use descriptive and unique contract IDs
2. Include comprehensive metadata and tags
3. Define clear ownership and contact information
4. Specify appropriate anonymization for sensitive data
5. Set realistic timeouts and execution windows
6. Document dependencies clearly
        """,
        "metadata": {
            "title": "ODCS Overview",
            "section": "general",
            "tags": ["odcs", "overview", "specification"],
            "category": "documentation"
        }
    }
    documents.append(odcs_overview)
    
    # Scheduling Best Practices
    scheduling_doc = {
        "document_id": "scheduling_best_practices",
        "content": """
# Scheduling Best Practices

## Frequency Selection
- **Hourly**: For real-time or near real-time data needs
- **Daily**: Most common for batch processing
- **Weekly/Monthly**: For aggregated reporting data

## Timeout Configuration
- Set realistic timeouts based on data volume
- Consider peak usage times
- Add buffer for unexpected delays
- Typical ranges: 30min-4hours for most jobs

## Dependency Management
- Clearly define upstream dependencies
- Avoid circular dependencies
- Use meaningful dependency names
- Consider data freshness requirements

## Execution Windows
- Schedule during low-usage periods
- Consider business hours and SLAs
- Account for different time zones
- Plan for maintenance windows
        """,
        "metadata": {
            "title": "Scheduling Best Practices",
            "section": "scheduling",
            "tags": ["scheduling", "best_practices", "airflow"],
            "category": "guidance"
        }
    }
    documents.append(scheduling_doc)
    
    # Anonymization Guide
    anonymization_doc = {
        "document_id": "anonymization_guide",
        "content": """
# Data Anonymization Guide

## Anonymization Methods

### Hashing
- Use for fields that need to be joinable
- Maintains referential integrity
- Examples: customer_id, account_id
- Algorithm: SHA-256 with salt

### Masking
- Use for fields that should be completely hidden
- Breaks referential integrity
- Examples: SSN, phone numbers, addresses
- Methods: partial masking, full replacement

## Field Selection Guidelines

### Always Anonymize
- Personal identifiers (SSN, passport numbers)
- Contact information (email, phone, address)
- Financial account numbers
- Medical record numbers

### Consider Anonymizing
- Customer IDs (use hashing)
- Transaction IDs (use hashing)
- IP addresses
- Device identifiers

### Never Anonymize
- Primary keys needed for joins
- Aggregate/summary fields
- Public reference data
- System-generated timestamps

## Compliance Considerations
- GDPR requirements for EU data
- HIPAA for healthcare data
- PCI DSS for payment data
- Industry-specific regulations
        """,
        "metadata": {
            "title": "Data Anonymization Guide",
            "section": "anonymization",
            "tags": ["anonymization", "privacy", "compliance", "gdpr", "hipaa"],
            "category": "guidance"
        }
    }
    documents.append(anonymization_doc)
    
    return documents


def validate_sample_data_integrity(storage_manager) -> dict:
    """
    Validate the integrity of sample data in storage.
    
    Args:
        storage_manager: LocalStorageManager instance
        
    Returns:
        Dictionary with validation results
    """
    validation_results = {
        "timestamp": datetime.now().isoformat(),
        "overall_valid": True,
        "templates": {"valid": 0, "invalid": 0, "errors": []},
        "contracts": {"valid": 0, "invalid": 0, "errors": []},
        "documents": {"valid": 0, "invalid": 0, "errors": []},
        "missing_required": [],
        "recommendations": []
    }
    
    try:
        # Validate templates
        templates = storage_manager.template_storage.list_templates()
        required_template_categories = ["finance", "healthcare", "retail", "manufacturing"]
        
        for template in templates:
            try:
                # Check template structure
                if not template.id or not template.name or not template.template_data:
                    validation_results["templates"]["invalid"] += 1
                    validation_results["templates"]["errors"].append(
                        f"Template {template.id} missing required fields"
                    )
                else:
                    validation_results["templates"]["valid"] += 1
            except Exception as e:
                validation_results["templates"]["invalid"] += 1
                validation_results["templates"]["errors"].append(f"Template validation error: {e}")
        
        # Check for missing required template categories
        existing_categories = {t.category for t in templates if hasattr(t, 'category')}
        missing_categories = set(required_template_categories) - existing_categories
        if missing_categories:
            validation_results["missing_required"].extend(
                [f"Template category: {cat}" for cat in missing_categories]
            )
            validation_results["overall_valid"] = False
        
        # Validate contracts
        contracts = storage_manager.datacontract_storage.list_datacontracts()
        for contract_info in contracts:
            try:
                contract_id = contract_info.get("id")
                if contract_id:
                    contract = storage_manager.datacontract_storage.load_datacontract(contract_id)
                    # Basic validation - check required sections
                    if (hasattr(contract, 'metadata') and hasattr(contract, 'scheduling') and
                        hasattr(contract, 'technical_ingestion') and hasattr(contract, 'functional_ingestion')):
                        validation_results["contracts"]["valid"] += 1
                    else:
                        validation_results["contracts"]["invalid"] += 1
                        validation_results["contracts"]["errors"].append(
                            f"Contract {contract_id} missing required sections"
                        )
                else:
                    validation_results["contracts"]["invalid"] += 1
                    validation_results["contracts"]["errors"].append("Contract missing ID")
            except Exception as e:
                validation_results["contracts"]["invalid"] += 1
                validation_results["contracts"]["errors"].append(f"Contract validation error: {e}")
        
        # Validate knowledge base documents
        documents = storage_manager.knowledge_base_storage.list_documents()
        required_doc_types = ["odcs_overview", "scheduling_best_practices", "anonymization_guide"]
        
        existing_doc_ids = {doc.get("document_id") for doc in documents}
        missing_docs = set(required_doc_types) - existing_doc_ids
        if missing_docs:
            validation_results["missing_required"].extend(
                [f"Knowledge base document: {doc}" for doc in missing_docs]
            )
            validation_results["overall_valid"] = False
        
        for doc in documents:
            try:
                if doc.get("content") and doc.get("metadata"):
                    validation_results["documents"]["valid"] += 1
                else:
                    validation_results["documents"]["invalid"] += 1
                    validation_results["documents"]["errors"].append(
                        f"Document {doc.get('document_id')} missing content or metadata"
                    )
            except Exception as e:
                validation_results["documents"]["invalid"] += 1
                validation_results["documents"]["errors"].append(f"Document validation error: {e}")
        
        # Generate recommendations
        if validation_results["templates"]["valid"] < 4:
            validation_results["recommendations"].append(
                "Consider adding more template examples for different industries"
            )
        
        if validation_results["contracts"]["valid"] == 0:
            validation_results["recommendations"].append(
                "Add sample DataContracts to demonstrate different use cases"
            )
        
        if validation_results["documents"]["valid"] < 3:
            validation_results["recommendations"].append(
                "Expand knowledge base with more documentation and examples"
            )
        
        # Set overall validity
        if (validation_results["templates"]["invalid"] > 0 or 
            validation_results["contracts"]["invalid"] > 0 or 
            validation_results["documents"]["invalid"] > 0 or
            validation_results["missing_required"]):
            validation_results["overall_valid"] = False
            
    except Exception as e:
        validation_results["overall_valid"] = False
        validation_results["templates"]["errors"].append(f"Validation system error: {e}")
    
    return validation_results


def migrate_sample_data(storage_manager, from_version: str = "1.0", to_version: str = "1.1") -> dict:
    """
    Migrate sample data between versions.
    
    Args:
        storage_manager: LocalStorageManager instance
        from_version: Source version
        to_version: Target version
        
    Returns:
        Dictionary with migration results
    """
    migration_results = {
        "timestamp": datetime.now().isoformat(),
        "from_version": from_version,
        "to_version": to_version,
        "successful": True,
        "items_migrated": 0,
        "items_updated": 0,
        "errors": [],
        "changes": []
    }
    
    try:
        # Version 1.0 to 1.1 migration example
        if from_version == "1.0" and to_version == "1.1":
            # Update template metadata format
            templates = storage_manager.template_storage.list_templates()
            for template in templates:
                try:
                    updated = False
                    
                    # Add new fields if missing
                    if not hasattr(template, 'complexity_level'):
                        template.complexity_level = "intermediate"
                        updated = True
                    
                    if not hasattr(template, 'last_updated'):
                        template.last_updated = datetime.now().isoformat()
                        updated = True
                    
                    # Update template data structure for v1.1
                    if 'api_version' in template.template_data.get('metadata', {}):
                        if template.template_data['metadata']['api_version'] == "v1.0":
                            template.template_data['metadata']['api_version'] = "v1.1"
                            updated = True
                    
                    if updated:
                        storage_manager.template_storage.save_template(template)
                        migration_results["items_updated"] += 1
                        migration_results["changes"].append(f"Updated template {template.id}")
                    
                    migration_results["items_migrated"] += 1
                    
                except Exception as e:
                    migration_results["errors"].append(f"Failed to migrate template {template.id}: {e}")
            
            # Update knowledge base documents
            documents = storage_manager.knowledge_base_storage.list_documents()
            for doc in documents:
                try:
                    doc_id = doc.get("document_id")
                    metadata = doc.get("metadata", {})
                    
                    updated = False
                    
                    # Add version information
                    if "version" not in metadata:
                        metadata["version"] = to_version
                        updated = True
                    
                    # Add last_updated timestamp
                    if "last_updated" not in metadata:
                        metadata["last_updated"] = datetime.now().isoformat()
                        updated = True
                    
                    if updated:
                        storage_manager.knowledge_base_storage.update_document(
                            doc_id, metadata=metadata
                        )
                        migration_results["items_updated"] += 1
                        migration_results["changes"].append(f"Updated document {doc_id}")
                    
                    migration_results["items_migrated"] += 1
                    
                except Exception as e:
                    migration_results["errors"].append(f"Failed to migrate document {doc_id}: {e}")
        
        else:
            migration_results["errors"].append(f"Unsupported migration path: {from_version} -> {to_version}")
            migration_results["successful"] = False
        
        # Update system version
        if migration_results["successful"] and not migration_results["errors"]:
            try:
                config_path = "config.json"
                if storage_manager.file_storage.exists(config_path):
                    import json
                    config_content = storage_manager.file_storage.read_text(config_path)
                    config_data = json.loads(config_content)
                    config_data["sample_data_version"] = to_version
                    config_data["last_migration"] = datetime.now().isoformat()
                    storage_manager.file_storage.write_text(config_path, json.dumps(config_data, indent=2))
                    migration_results["changes"].append("Updated system configuration")
            except Exception as e:
                migration_results["errors"].append(f"Failed to update system version: {e}")
        
        if migration_results["errors"]:
            migration_results["successful"] = False
            
    except Exception as e:
        migration_results["successful"] = False
        migration_results["errors"].append(f"Migration system error: {e}")
    
    return migration_results


def initialize_sample_data_with_validation(storage_manager, force_recreate: bool = False) -> dict:
    """
    Initialize sample data with comprehensive validation and error handling.
    
    Args:
        storage_manager: LocalStorageManager instance
        force_recreate: Whether to recreate existing data
        
    Returns:
        Dictionary with initialization results
    """
    init_results = {
        "timestamp": datetime.now().isoformat(),
        "successful": True,
        "force_recreate": force_recreate,
        "templates": {"created": 0, "skipped": 0, "errors": []},
        "contracts": {"created": 0, "skipped": 0, "errors": []},
        "documents": {"created": 0, "skipped": 0, "errors": []},
        "validation": None,
        "recommendations": []
    }
    
    try:
        # Check existing data if not forcing recreation
        if not force_recreate:
            existing_templates = storage_manager.template_storage.list_templates()
            existing_contracts = storage_manager.datacontract_storage.list_datacontracts()
            existing_documents = storage_manager.knowledge_base_storage.list_documents()
            
            if existing_templates or existing_contracts or existing_documents:
                init_results["recommendations"].append(
                    "Sample data already exists. Use force_recreate=True to overwrite."
                )
        
        # Create sample templates
        templates = create_sample_templates()
        existing_template_ids = {t.id for t in storage_manager.template_storage.list_templates()}
        
        for template in templates:
            try:
                if template.id in existing_template_ids and not force_recreate:
                    init_results["templates"]["skipped"] += 1
                else:
                    storage_manager.template_storage.save_template(template)
                    init_results["templates"]["created"] += 1
            except Exception as e:
                init_results["templates"]["errors"].append(f"Failed to save template {template.id}: {e}")
        
        # Create sample contracts
        contracts = create_sample_datacontracts()
        existing_contract_ids = {c.get("id") for c in storage_manager.datacontract_storage.list_datacontracts()}
        
        for contract in contracts:
            try:
                contract_id = contract.metadata.id
                if contract_id in existing_contract_ids and not force_recreate:
                    init_results["contracts"]["skipped"] += 1
                else:
                    storage_manager.datacontract_storage.save_datacontract(contract, contract_id)
                    # Also create initial version
                    storage_manager.version_storage.save_version(
                        contract_id, contract, "Initial sample contract"
                    )
                    init_results["contracts"]["created"] += 1
            except Exception as e:
                init_results["contracts"]["errors"].append(f"Failed to save contract {contract.metadata.id}: {e}")
        
        # Create sample knowledge base documents
        documents = create_sample_knowledge_base_documents()
        existing_doc_ids = {d.get("document_id") for d in storage_manager.knowledge_base_storage.list_documents()}
        
        for doc in documents:
            try:
                doc_id = doc["document_id"]
                if doc_id in existing_doc_ids and not force_recreate:
                    init_results["documents"]["skipped"] += 1
                else:
                    storage_manager.knowledge_base_storage.save_document(
                        doc_id, doc["content"], doc["metadata"]
                    )
                    init_results["documents"]["created"] += 1
            except Exception as e:
                init_results["documents"]["errors"].append(f"Failed to save document {doc['document_id']}: {e}")
        
        # Validate the created data
        validation_results = validate_sample_data_integrity(storage_manager)
        init_results["validation"] = validation_results
        
        if not validation_results["overall_valid"]:
            init_results["successful"] = False
            init_results["recommendations"].append("Data validation failed. Check validation results for details.")
        
        # Generate recommendations
        total_errors = (len(init_results["templates"]["errors"]) + 
                       len(init_results["contracts"]["errors"]) + 
                       len(init_results["documents"]["errors"]))
        
        if total_errors > 0:
            init_results["successful"] = False
            init_results["recommendations"].append(f"Encountered {total_errors} errors during initialization.")
        
        if (init_results["templates"]["created"] == 0 and 
            init_results["contracts"]["created"] == 0 and 
            init_results["documents"]["created"] == 0):
            init_results["recommendations"].append("No new data was created. All items may already exist.")
        
    except Exception as e:
        init_results["successful"] = False
        init_results["templates"]["errors"].append(f"Initialization system error: {e}")
    
    return init_results


def populate_sample_data(storage_manager) -> dict:
    """
    Populate storage with sample data.
    
    Args:
        storage_manager: LocalStorageManager instance
        
    Returns:
        Dictionary with counts of created items
    """
    # Use the enhanced initialization function for backward compatibility
    results = initialize_sample_data_with_validation(storage_manager, force_recreate=False)
    
    # Convert to old format for backward compatibility
    return {
        "templates": results["templates"]["created"],
        "contracts": results["contracts"]["created"], 
        "documents": results["documents"]["created"],
        "errors": (results["templates"]["errors"] + 
                  results["contracts"]["errors"] + 
                  results["documents"]["errors"])
    }