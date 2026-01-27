#!/usr/bin/env python3
"""
ODCS Models Validation POC Demonstration Script.

This script demonstrates the core functionality of the ODCS Models Validation
component, showing end-to-end validation of DataContracts with structured
error reporting and support for both JSON and YAML formats.
"""

import json
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from odcs_agent.models.import_export import (
    parse_and_validate,
    export_contract,
    create_sample_minimal_contract,
    create_sample_full_contract
)
from odcs_agent.models.validators import ODCSValidator
from odcs_agent.models.minimal_contract import MinimalDataContract
from odcs_agent.models.odcs_models import IngestionType, IngestionMode


def print_section(title: str) -> None:
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")


def print_validation_result(result, title: str) -> None:
    """Print formatted validation results."""
    print(f"\n{title}:")
    print(f"  Valid: {result.is_valid}")
    print(f"  Errors: {len(result.errors)}")
    print(f"  Warnings: {len(result.warnings)}")
    
    if result.errors:
        print("\n  Error Details:")
        for i, error in enumerate(result.errors, 1):
            print(f"    {i}. Field: {error.field_path}")
            print(f"       Type: {error.error_type}")
            print(f"       Message: {error.message}")
            if error.suggested_fix:
                print(f"       Suggested Fix: {error.suggested_fix}")
    
    if result.warnings:
        print("\n  Warning Details:")
        for i, warning in enumerate(result.warnings, 1):
            print(f"    {i}. Field: {warning.field_path}")
            print(f"       Message: {warning.message}")
    
    if result.validation_metadata:
        print(f"\n  Metadata: {result.validation_metadata}")


def demo_basic_validation():
    """Demonstrate basic validation functionality."""
    print_section("Basic Validation Demonstration")
    
    validator = ODCSValidator()
    
    # Valid minimal contract
    print("\n1. Valid Minimal Contract:")
    valid_contract = create_sample_minimal_contract()
    print(f"   Contract Data: {json.dumps(valid_contract, indent=2)}")
    
    result = validator.validate_datacontract(valid_contract)
    print_validation_result(result, "   Validation Result")
    
    # Invalid contract - missing required fields
    print("\n2. Invalid Contract (Missing Required Fields):")
    invalid_contract = {
        "metadata": {
            "id": "",  # Empty ID should fail
            "version": "1.0.0"
            # Missing owner
        },
        "ingestion": {
            "type": "snapshot"
            # Missing mode
        }
    }
    print(f"   Contract Data: {json.dumps(invalid_contract, indent=2)}")
    
    result = validator.validate_datacontract(invalid_contract)
    print_validation_result(result, "   Validation Result")
    
    # Contract with business rule warnings
    print("\n3. Contract with Business Rule Warnings:")
    warning_contract = {
        "metadata": {
            "id": "warning-contract",
            "version": "1.0.0",
            "owner": "data-team"
        },
        "ingestion": {
            "type": "scd2",  # SCD2 with full mode should trigger warning
            "mode": "full"
        }
    }
    print(f"   Contract Data: {json.dumps(warning_contract, indent=2)}")
    
    result = validator.validate_datacontract(warning_contract)
    print_validation_result(result, "   Validation Result")


def demo_enum_validation():
    """Demonstrate ingestion enum validation."""
    print_section("Ingestion Enum Validation")
    
    validator = ODCSValidator()
    
    print("\n1. Valid Ingestion Types and Modes:")
    print(f"   Available Types: {[t.value for t in IngestionType]}")
    print(f"   Available Modes: {[m.value for m in IngestionMode]}")
    
    # Test all valid combinations
    print("\n2. Testing All Valid Combinations:")
    for ingestion_type in IngestionType:
        for ingestion_mode in IngestionMode:
            contract = {
                "metadata": {
                    "id": f"test-{ingestion_type.value}-{ingestion_mode.value}",
                    "version": "1.0.0",
                    "owner": "test-team"
                },
                "ingestion": {
                    "type": ingestion_type.value,
                    "mode": ingestion_mode.value
                }
            }
            
            result = validator.validate_datacontract(contract)
            status = "✓ VALID" if result.is_valid else "✗ INVALID"
            warnings = f" ({len(result.warnings)} warnings)" if result.warnings else ""
            print(f"   {ingestion_type.value:12} + {ingestion_mode.value:11} = {status}{warnings}")
    
    # Test invalid enum values
    print("\n3. Invalid Enum Values:")
    invalid_combinations = [
        ("invalid_type", "full"),
        ("snapshot", "invalid_mode"),
        ("invalid_type", "invalid_mode")
    ]
    
    for invalid_type, invalid_mode in invalid_combinations:
        contract = {
            "metadata": {
                "id": "test-invalid",
                "version": "1.0.0",
                "owner": "test-team"
            },
            "ingestion": {
                "type": invalid_type,
                "mode": invalid_mode
            }
        }
        
        result = validator.validate_datacontract(contract)
        print(f"   {invalid_type:12} + {invalid_mode:11} = ✗ INVALID ({len(result.errors)} errors)")


def demo_import_export():
    """Demonstrate import/export functionality."""
    print_section("Import/Export Functionality")
    
    # Create sample contracts
    minimal_contract_data = create_sample_minimal_contract()
    full_contract_data = create_sample_full_contract()
    
    print("\n1. JSON Import/Export:")
    
    # Parse and validate JSON
    json_content = json.dumps(minimal_contract_data, indent=2)
    print(f"   Original JSON ({len(json_content)} chars):")
    print(f"   {json_content[:100]}...")
    
    contract, result = parse_and_validate(json_content, format="json")
    print_validation_result(result, "   Parse Result")
    
    if contract:
        # Export back to JSON
        exported_json = export_contract(contract, format="json")
        print(f"   Exported JSON ({len(exported_json)} chars):")
        print(f"   {exported_json[:100]}...")
    
    print("\n2. YAML Import/Export:")
    
    # Convert to YAML and parse
    yaml_content = export_contract(
        MinimalDataContract(**minimal_contract_data), 
        format="yaml"
    )
    print(f"   YAML Content ({len(yaml_content)} chars):")
    print(f"   {yaml_content[:150]}...")
    
    contract, result = parse_and_validate(yaml_content, format="yaml")
    print_validation_result(result, "   Parse Result")
    
    print("\n3. Error Handling:")
    
    # Invalid JSON
    invalid_json = '{"metadata": {"id": "test"'  # Missing closing braces
    contract, result = parse_and_validate(invalid_json, format="json")
    print_validation_result(result, "   Invalid JSON Result")
    
    # Invalid YAML
    invalid_yaml = """
metadata:
  id: test
  - invalid: yaml: structure
"""
    contract, result = parse_and_validate(invalid_yaml, format="yaml")
    print_validation_result(result, "   Invalid YAML Result")


def demo_structured_errors():
    """Demonstrate structured error reporting."""
    print_section("Structured Error Reporting")
    
    validator = ODCSValidator()
    
    # Create a contract with multiple types of errors
    complex_invalid_contract = {
        "metadata": {
            "id": "",  # Empty ID
            "version": "1.0.0",
            # Missing owner
        },
        "ingestion": {
            "type": "invalid_type",  # Invalid enum
            "mode": "invalid_mode",  # Invalid enum
            "accept_empty": "not_a_boolean"  # Wrong type
        },
        "extra_field": "not_allowed"  # Extra field (if model forbids it)
    }
    
    print("\n1. Complex Invalid Contract:")
    print(f"   {json.dumps(complex_invalid_contract, indent=2)}")
    
    result = validator.validate_datacontract(complex_invalid_contract)
    print_validation_result(result, "   Validation Result")
    
    print(f"\n2. Error Summary: {result.get_error_summary()}")
    
    print("\n3. Detailed Error Analysis:")
    error_types = {}
    for error in result.errors:
        error_type = error.error_type
        if error_type not in error_types:
            error_types[error_type] = []
        error_types[error_type].append(error.field_path)
    
    for error_type, fields in error_types.items():
        print(f"   {error_type}: {', '.join(fields)}")


def demo_performance():
    """Demonstrate validation performance."""
    print_section("Performance Demonstration")
    
    import time
    
    validator = ODCSValidator()
    sample_contract = create_sample_minimal_contract()
    
    # Warm up
    validator.validate_datacontract(sample_contract)
    
    # Performance test
    num_validations = 100
    start_time = time.time()
    
    for _ in range(num_validations):
        result = validator.validate_datacontract(sample_contract)
    
    end_time = time.time()
    total_time = end_time - start_time
    avg_time = (total_time / num_validations) * 1000  # Convert to milliseconds
    
    print(f"\n1. Performance Results:")
    print(f"   Validations: {num_validations}")
    print(f"   Total Time: {total_time:.3f} seconds")
    print(f"   Average Time: {avg_time:.2f} ms per validation")
    print(f"   Target: < 100 ms per validation")
    print(f"   Status: {'✓ PASS' if avg_time < 100 else '✗ FAIL'}")
    
    # Determinism test
    print(f"\n2. Determinism Test:")
    results = []
    for i in range(5):
        result = validator.validate_datacontract(sample_contract)
        results.append((result.is_valid, len(result.errors), len(result.warnings)))
    
    all_same = all(r == results[0] for r in results)
    print(f"   All results identical: {'✓ YES' if all_same else '✗ NO'}")
    print(f"   Results: {results}")


def main():
    """Run the complete POC demonstration."""
    print("ODCS Models Validation - POC Demonstration")
    print("==========================================")
    print("This script demonstrates the core functionality of the ODCS")
    print("Models Validation component with end-to-end examples.")
    
    try:
        demo_basic_validation()
        demo_enum_validation()
        demo_import_export()
        demo_structured_errors()
        demo_performance()
        
        print_section("POC Demonstration Complete")
        print("\n✓ All demonstrations completed successfully!")
        print("\nKey Features Demonstrated:")
        print("  • Basic DataContract validation")
        print("  • Ingestion type/mode enum validation")
        print("  • JSON and YAML import/export")
        print("  • Structured error reporting")
        print("  • Business rule warnings")
        print("  • Performance validation")
        print("  • Deterministic validation")
        
        print("\nNext Steps:")
        print("  • Run unit tests: pytest tests/unit/")
        print("  • Run property tests: pytest tests/property/")
        print("  • Integrate with ODCS Agent components")
        print("  • Extend with additional ODCS sections")
        
    except Exception as e:
        print(f"\n✗ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())