"""
Pydantic validators for ODCS DataContract validation.

These validators provide deterministic validation of ODCS structure and fields
with detailed error reporting and business rule enforcement.
"""

from typing import Any, Dict, List, Optional, Union

from pydantic import ValidationError as PydanticValidationError

from .base import ODCSBaseModel, ValidationError, ValidationResult
from .minimal_contract import MinimalDataContract
from .odcs_models import DataContract, IngestionType, IngestionMode


class ODCSValidator:
    """Main validator class for ODCS documents.
    
    Provides comprehensive validation with structured error reporting
    and business rule enforcement.
    """
    
    def __init__(self):
        """Initialize the ODCS validator."""
        self.validation_rules = []
    
    def validate_datacontract(
        self, 
        contract_data: Union[Dict[str, Any], str]
    ) -> ValidationResult:
        """Validate complete DataContract document.
        
        :param contract_data: Contract data as dict or JSON string
        :returns: Validation result with errors and warnings
        """
        result = ValidationResult(is_valid=True)
        
        try:
            # Parse string input if needed
            if isinstance(contract_data, str):
                import json
                try:
                    contract_data = json.loads(contract_data)
                except json.JSONDecodeError as e:
                    result.add_error(
                        field_path="root",
                        message=f"Invalid JSON format: {str(e)}",
                        error_type="parse_error",
                        suggested_fix="Ensure the input is valid JSON"
                    )
                    return result
            
            # Validate using Pydantic model
            try:
                # Try minimal contract first for POC
                if self._is_minimal_contract(contract_data):
                    contract = MinimalDataContract(**contract_data)
                    # Add business rule validation
                    violations = contract.validate_business_rules()
                    for violation in violations:
                        result.add_warning(
                            field_path="business_rules",
                            message=violation,
                            suggested_fix="Review business rule compliance"
                        )
                else:
                    # Use full DataContract model
                    contract = DataContract(**contract_data)
                
                # Add validation metadata
                result.validation_metadata["contract_type"] = type(contract).__name__
                result.validation_metadata["validation_timestamp"] = self._get_timestamp()
                
            except PydanticValidationError as e:
                # Convert Pydantic errors to our structured format
                for error in e.errors():
                    field_path = ".".join(str(loc) for loc in error["loc"])
                    result.add_error(
                        field_path=field_path,
                        message=error["msg"],
                        error_type=error["type"],
                        current_value=error.get("input"),
                        suggested_fix=self._get_suggested_fix(error)
                    )
        
        except Exception as e:
            result.add_error(
                field_path="root",
                message=f"Unexpected validation error: {str(e)}",
                error_type="system_error"
            )
        
        return result
    
    def validate_ingestion_config(
        self, 
        ingestion_data: Dict[str, Any]
    ) -> ValidationResult:
        """Validate ingestion configuration section.
        
        :param ingestion_data: Ingestion configuration data
        :returns: Validation result
        """
        result = ValidationResult(is_valid=True)
        
        try:
            # Validate required fields
            required_fields = ["type", "mode"]
            for field in required_fields:
                if field not in ingestion_data:
                    result.add_error(
                        field_path=f"ingestion.{field}",
                        message=f"Missing required field: {field}",
                        error_type="missing_field",
                        suggested_fix=f"Add {field} field to ingestion configuration"
                    )
            
            # Validate enum values
            if "type" in ingestion_data:
                ingestion_type = ingestion_data["type"]
                valid_types = [t.value for t in IngestionType]
                if ingestion_type not in valid_types:
                    result.add_error(
                        field_path="ingestion.type",
                        message=f"Invalid ingestion type: {ingestion_type}",
                        error_type="invalid_enum",
                        current_value=ingestion_type,
                        suggested_fix=f"Use one of: {', '.join(valid_types)}"
                    )
            
            if "mode" in ingestion_data:
                ingestion_mode = ingestion_data["mode"]
                valid_modes = [m.value for m in IngestionMode]
                if ingestion_mode not in valid_modes:
                    result.add_error(
                        field_path="ingestion.mode",
                        message=f"Invalid ingestion mode: {ingestion_mode}",
                        error_type="invalid_enum",
                        current_value=ingestion_mode,
                        suggested_fix=f"Use one of: {', '.join(valid_modes)}"
                    )
        
        except Exception as e:
            result.add_error(
                field_path="ingestion",
                message=f"Error validating ingestion config: {str(e)}",
                error_type="validation_error"
            )
        
        return result
    
    def _is_minimal_contract(self, contract_data: Dict[str, Any]) -> bool:
        """Check if contract data matches minimal contract structure.
        
        :param contract_data: Contract data to check
        :returns: True if minimal contract structure
        """
        # Check for minimal contract indicators
        has_minimal_metadata = (
            "metadata" in contract_data and 
            isinstance(contract_data["metadata"], dict) and
            "id" in contract_data["metadata"]
        )
        
        has_ingestion = (
            "ingestion" in contract_data and
            isinstance(contract_data["ingestion"], dict)
        )
        
        # Minimal contract has metadata and ingestion but not scheduling
        has_scheduling = "scheduling" in contract_data
        
        return has_minimal_metadata and has_ingestion and not has_scheduling
    
    def _get_suggested_fix(self, error: Dict[str, Any]) -> Optional[str]:
        """Generate suggested fix for validation error.
        
        :param error: Pydantic validation error
        :returns: Suggested fix message
        """
        error_type = error.get("type", "")
        
        if error_type == "missing":
            return f"Add the required field: {error.get('loc', ['unknown'])[-1]}"
        elif error_type == "string_type":
            return "Provide a string value"
        elif error_type == "int_parsing":
            return "Provide a valid integer"
        elif error_type == "enum":
            return "Use one of the allowed enum values"
        else:
            return None
    
    def _get_timestamp(self) -> str:
        """Get current timestamp for validation metadata."""
        from datetime import datetime
        return datetime.utcnow().isoformat()


# Legacy validator classes for backward compatibility
class ContractMetadataValidator(ODCSBaseModel):
    """Legacy validator for backward compatibility."""
    pass


class SchedulingValidator(ODCSBaseModel):
    """Legacy validator for backward compatibility."""
    pass


class TechnicalIngestionValidator(ODCSBaseModel):
    """Legacy validator for backward compatibility."""
    pass


class FunctionalIngestionValidator(ODCSBaseModel):
    """Legacy validator for backward compatibility."""
    pass


class DataContractValidator:
    """
    Main validator for complete ODCS DataContracts.
    
    Provides validation for all sections of an ODCS DataContract
    with comprehensive error reporting and suggestions.
    """
    
    def __init__(self, contract_data: Optional[Dict[str, Any]] = None, **data):
        """Initialize validator with contract data."""
        # Handle both direct contract_data parameter and **data kwargs
        if contract_data is not None:
            self._contract_data = contract_data
        else:
            self._contract_data = data or {}
    
    @property
    def contract_data(self) -> Dict[str, Any]:
        """Get contract data."""
        return self._contract_data
    
    @contract_data.setter
    def contract_data(self, value: Dict[str, Any]) -> None:
        """Set contract data."""
        self._contract_data = value
    
    def validate_full(self) -> ValidationResult:
        """
        Validate the complete DataContract.
        
        Returns:
            ValidationResult with validation status and errors
        """
        errors = []
        warnings = []
        
        try:
            # Validate each section if present
            if 'metadata' in self._contract_data:
                metadata_result = self._validate_metadata(self._contract_data['metadata'])
                errors.extend(metadata_result.errors)
                warnings.extend(metadata_result.warnings)
            
            if 'scheduling' in self._contract_data:
                scheduling_result = self._validate_scheduling(self._contract_data['scheduling'])
                errors.extend(scheduling_result.errors)
                warnings.extend(scheduling_result.warnings)
            
            if 'technical_ingestion' in self._contract_data:
                tech_result = self._validate_technical_ingestion(self._contract_data['technical_ingestion'])
                errors.extend(tech_result.errors)
                warnings.extend(tech_result.warnings)
            
            if 'functional_ingestion' in self._contract_data:
                func_result = self._validate_functional_ingestion(self._contract_data['functional_ingestion'])
                errors.extend(func_result.errors)
                warnings.extend(func_result.warnings)
            
            return ValidationResult(
                is_valid=len(errors) == 0,
                errors=errors,
                warnings=warnings
            )
            
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                errors=[ValidationError(field="general", message=str(e))],
                warnings=warnings
            )
    
    def _validate_metadata(self, metadata: Dict[str, Any]) -> ValidationResult:
        """Validate metadata section."""
        try:
            ContractMetadataValidator(**metadata)
            return ValidationResult(is_valid=True, errors=[], warnings=[])
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                errors=[ValidationError(field="metadata", message=str(e))],
                warnings=[]
            )
    
    def _validate_scheduling(self, scheduling: Dict[str, Any]) -> ValidationResult:
        """Validate scheduling section."""
        try:
            SchedulingValidator(**scheduling)
            return ValidationResult(is_valid=True, errors=[], warnings=[])
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                errors=[ValidationError(field="scheduling", message=str(e))],
                warnings=[]
            )
    
    def _validate_technical_ingestion(self, tech_ingestion: Dict[str, Any]) -> ValidationResult:
        """Validate technical ingestion section."""
        try:
            TechnicalIngestionValidator(**tech_ingestion)
            return ValidationResult(is_valid=True, errors=[], warnings=[])
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                errors=[ValidationError(field="technical_ingestion", message=str(e))],
                warnings=[]
            )
    
    def _validate_functional_ingestion(self, func_ingestion: Dict[str, Any]) -> ValidationResult:
        """Validate functional ingestion section."""
        try:
            FunctionalIngestionValidator(**func_ingestion)
            return ValidationResult(is_valid=True, errors=[], warnings=[])
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                errors=[ValidationError(field="functional_ingestion", message=str(e))],
                warnings=[]
            )
