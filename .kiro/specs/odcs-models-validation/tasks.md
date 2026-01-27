# ODCS Models Validation - POC Tasks

## Overview
This task list focuses on delivering a minimal viable POC that demonstrates core ODCS validation functionality quickly. The POC will implement essential models and validation to prove the concept works before building the full feature set.

## POC Success Criteria
- Basic DataContract validation working end-to-end
- Core ingestion models (IngestionType, IngestionMode) functional
- Simple validation error reporting
- One working example of each major model type
- Basic property-based test demonstrating validation correctness

## Task List

### Phase 1: Foundation (Essential for POC)

- [x] 1.1 Create base model infrastructure
  - Implement `ODCSBaseModel` with Pydantic v2 configuration
  - Add basic validation patterns and error handling
  - Create minimal `ValidationResult` and `ValidationError` classes
  - **Validates Requirements:** FR-1.1, FR-6.1

- [x] 1.2 Implement core ingestion models
  - Create `IngestionType` enum (SNAPSHOT, CONSOLIDATION, ACCUMULATION, SCD2)
  - Create `IngestionMode` enum (FULL, INCREMENTAL)
  - Implement `Ingestion` model with type, mode, accept_empty fields
  - Add basic field validation for ingestion combinations
  - **Validates Requirements:** FR-1.3, FR-1.4

- [x] 1.3 Create minimal DataContract model
  - Implement basic `DataContract` class with metadata and ingestion sections only
  - Add `ContractMetadata` model with essential fields
  - Ensure model can parse and validate simple JSON/YAML input
  - **Validates Requirements:** FR-1.2, FR-3.1

### Phase 2: Core Validation (POC Demonstration)

- [x] 2.1 Implement basic validation framework
  - Create `ODCSValidator` class with `validate_datacontract` method
  - Add structured error collection and reporting
  - Implement field path tracking for nested validation errors
  - **Validates Requirements:** FR-1.5, FR-6.1, FR-6.2

- [x] 2.2 Add source and target models (minimal)
  - Create basic `SourceConfiguration` with type and connection_params
  - Create basic `TargetConfiguration` with type and path_pattern
  - Support at least SQL_SERVER source and AWS_S3 target for POC
  - **Validates Requirements:** FR-2.1, FR-2.2

- [x] 2.3 Create simple import/export functionality
  - Implement JSON parsing and validation
  - Add basic YAML support using PyYAML
  - Create `parse_and_validate` function for string input
  - **Validates Requirements:** FR-3.1, FR-3.2

### Phase 3: POC Testing and Validation

- [x] 3.1 Write unit tests for core models
  - Test `Ingestion` model with all enum combinations
  - Test `DataContract` validation with valid and invalid inputs
  - Test error reporting structure and field paths
  - **Validates Requirements:** FR-1.6, FR-6.3

- [x] 3.2 Create property-based test for validation determinism
  - Implement test that validates same input produces same result
  - Use Hypothesis to generate diverse DataContract structures
  - Verify validation is deterministic across multiple runs
  - **Validates Requirements:** Correctness Property 1

- [x] 3.3 Build POC demonstration script
  - Create example script showing end-to-end validation
  - Include examples of valid and invalid DataContracts
  - Demonstrate structured error reporting
  - Show JSON and YAML parsing capabilities

### Phase 4: POC Polish (Optional for speed)

- [ ] 4.1* Add basic performance validation
  - Ensure validation completes under 100ms for typical contracts
  - Add simple performance benchmarking
  - **Validates Requirements:** NFR-1

- [ ] 4.2* Create minimal documentation
  - Add docstrings to all public classes and methods
  - Create simple usage examples
  - Document POC limitations and future roadmap

## Implementation Notes

### POC Scope Limitations
- **Excluded from POC:** Full pipeline orchestration, anonymization, advanced validation rules
- **Minimal Implementation:** Only essential fields and validation rules
- **Single Version:** Focus on current ODCS version only
- **Basic Error Handling:** Simple error collection without advanced suggestions

### Quick Implementation Strategy
1. **Start with existing models:** Leverage any existing code in `src/odcs_agent/models/`
2. **Use Pydantic defaults:** Minimize custom validation logic initially
3. **JSON-first:** Focus on JSON parsing, add YAML as secondary
4. **Essential fields only:** Implement minimum required fields per model
5. **Defer optimization:** Focus on correctness over performance initially

### POC Success Metrics
- [x] Can validate a complete DataContract JSON in under 100ms
- [x] Produces structured errors for invalid inputs
- [x] Supports all 4 IngestionType values and 2 IngestionMode values
- [x] Property-based test passes with 100+ generated inputs
- [x] Demonstration script runs without errors

### Dependencies
- Pydantic v2.x
- PyYAML (for YAML support)
- Hypothesis (for property-based testing)
- pytest (for unit testing)

### File Structure for POC
```
src/odcs_agent/models/
├── __init__.py           # Export main classes
├── base.py              # ODCSBaseModel, ValidationResult
├── ingestion.py         # IngestionType, IngestionMode, Ingestion
├── odcs_models.py       # DataContract, ContractMetadata
├── source.py            # Basic SourceConfiguration
├── target.py            # Basic TargetConfiguration
└── validators.py        # ODCSValidator class

tests/unit/
├── test_ingestion_models.py
├── test_datacontract_validation.py
└── test_validation_determinism.py (property-based)

examples/
└── poc_demo.py          # Demonstration script
```

This POC task list prioritizes speed and focuses on proving the core concept works before implementing the full feature set. Tasks marked with `*` are optional and can be deferred if speed is critical.