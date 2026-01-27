"""
Import and export functionality for ODCS DataContracts.

This module provides utilities for parsing and exporting ODCS contracts
in various formats (JSON, YAML) with validation support.
"""

import json
from typing import Any, Dict, Union

import yaml
from pydantic import ValidationError as PydanticValidationError

from .base import ValidationResult
from .minimal_contract import MinimalDataContract
from .odcs_models import DataContract
from .validators import ODCSValidator


def parse_and_validate(
    content: str, 
    format: str = "json",
    use_minimal: bool = True
) -> tuple[Union[MinimalDataContract, DataContract, None], ValidationResult]:
    """Parse and validate ODCS contract from string content.
    
    :param content: Contract content as string
    :param format: Input format ('json' or 'yaml')
    :param use_minimal: Whether to use minimal contract model
    :returns: Tuple of (parsed_contract, validation_result)
    """
    validator = ODCSValidator()
    
    try:
        # Parse content based on format
        if format.lower() == "json":
            contract_data = json.loads(content)
        elif format.lower() == "yaml":
            contract_data = yaml.safe_load(content)
        else:
            result = ValidationResult(is_valid=False)
            result.add_error(
                field_path="format",
                message=f"Unsupported format: {format}",
                error_type="format_error",
                suggested_fix="Use 'json' or 'yaml' format"
            )
            return None, result
        
        # Validate the parsed data
        validation_result = validator.validate_datacontract(contract_data)
        
        if validation_result.is_valid:
            # Create the appropriate model instance
            try:
                if use_minimal and validator._is_minimal_contract(contract_data):
                    contract = MinimalDataContract(**contract_data)
                else:
                    contract = DataContract(**contract_data)
                return contract, validation_result
            except PydanticValidationError as e:
                # This shouldn't happen if validation passed, but handle it
                validation_result.is_valid = False
                for error in e.errors():
                    field_path = ".".join(str(loc) for loc in error["loc"])
                    validation_result.add_error(
                        field_path=field_path,
                        message=error["msg"],
                        error_type=error["type"]
                    )
                return None, validation_result
        else:
            return None, validation_result
    
    except json.JSONDecodeError as e:
        result = ValidationResult(is_valid=False)
        result.add_error(
            field_path="json_parse",
            message=f"Invalid JSON: {str(e)}",
            error_type="parse_error",
            suggested_fix="Check JSON syntax and formatting"
        )
        return None, result
    
    except yaml.YAMLError as e:
        result = ValidationResult(is_valid=False)
        result.add_error(
            field_path="yaml_parse",
            message=f"Invalid YAML: {str(e)}",
            error_type="parse_error",
            suggested_fix="Check YAML syntax and formatting"
        )
        return None, result
    
    except Exception as e:
        result = ValidationResult(is_valid=False)
        result.add_error(
            field_path="parse",
            message=f"Unexpected parsing error: {str(e)}",
            error_type="system_error"
        )
        return None, result


def export_contract(
    contract: Union[MinimalDataContract, DataContract],
    format: str = "json",
    indent: int = 2
) -> str:
    """Export validated contract to specified format.
    
    :param contract: Contract instance to export
    :param format: Output format ('json' or 'yaml')
    :param indent: Indentation for pretty printing
    :returns: Formatted contract string
    :raises ValueError: If format is not supported
    """
    # Convert to dictionary
    contract_dict = contract.model_dump(exclude_unset=True)
    
    if format.lower() == "json":
        return json.dumps(contract_dict, indent=indent, ensure_ascii=False)
    elif format.lower() == "yaml":
        return yaml.dump(
            contract_dict, 
            default_flow_style=False, 
            indent=indent,
            allow_unicode=True
        )
    else:
        raise ValueError(f"Unsupported export format: {format}")


def validate_contract_file(file_path: str) -> ValidationResult:
    """Validate ODCS contract from file.
    
    :param file_path: Path to contract file
    :returns: Validation result
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Determine format from file extension
        if file_path.endswith('.json'):
            format = 'json'
        elif file_path.endswith(('.yaml', '.yml')):
            format = 'yaml'
        else:
            result = ValidationResult(is_valid=False)
            result.add_error(
                field_path="file_format",
                message="Cannot determine file format from extension",
                error_type="format_error",
                suggested_fix="Use .json, .yaml, or .yml file extension"
            )
            return result
        
        _, validation_result = parse_and_validate(content, format)
        return validation_result
    
    except FileNotFoundError:
        result = ValidationResult(is_valid=False)
        result.add_error(
            field_path="file",
            message=f"File not found: {file_path}",
            error_type="file_error",
            suggested_fix="Check file path and permissions"
        )
        return result
    
    except Exception as e:
        result = ValidationResult(is_valid=False)
        result.add_error(
            field_path="file",
            message=f"Error reading file: {str(e)}",
            error_type="file_error"
        )
        return result


def create_sample_minimal_contract() -> Dict[str, Any]:
    """Create a sample minimal contract for testing.
    
    :returns: Sample contract data as dictionary
    """
    return {
        "metadata": {
            "id": "sample-contract-001",
            "version": "1.0.0",
            "owner": "data-team",
            "description": "Sample minimal ODCS contract for testing"
        },
        "ingestion": {
            "type": "snapshot",
            "mode": "full",
            "accept_empty": False,
            "source_table": "source_table",
            "target_table": "target_table"
        }
    }


def create_sample_full_contract() -> Dict[str, Any]:
    """Create a sample full contract for testing.
    
    :returns: Sample full contract data as dictionary
    """
    return {
        "metadata": {
            "api_version": "1.0.0",
            "kind": "DataContract",
            "id": "sample-full-contract-001",
            "version": "1.0.0",
            "status": "active",
            "description": "Sample full ODCS contract for testing",
            "owner": "data-team",
            "contact": "data-team@company.com"
        },
        "scheduling": {
            "scheduler": "airflow",
            "schedule": {
                "frequency": "daily",
                "start_time": "02:00"
            }
        },
        "technical_ingestion": {
            "environment": {
                "platform": "databricks"
            },
            "source": {
                "type": "sql_server",
                "connection": "prod_db"
            },
            "target": {
                "type": "s3",
                "bucket": "data-lake"
            }
        },
        "functional_ingestion": {
            "environment": {
                "platform": "databricks"
            },
            "ingestion": {
                "type": "snapshot",
                "mode": "full"
            },
            "source": {
                "table": "source_table"
            },
            "target": {
                "table": "target_table"
            }
        }
    }