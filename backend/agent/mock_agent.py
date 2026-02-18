"""Mock ODCS Agent for development without AWS Bedrock."""

import json
import logging
from datetime import datetime
from typing import Any

from backend.models.odcs_models import DataContract

logger = logging.getLogger(__name__)


class MockODCSAgent:
    """Mock agent for development that doesn't require AWS Bedrock."""

    def __init__(self, config: Any = None, **kwargs):
        """Initialize mock agent."""
        self.config = config
        logger.info("Mock ODCS Agent initialized (development mode)")

    def generate_contract_structured(
        self, message: str, context: dict[str, Any]
    ) -> Any:
        """Generate a mock ODCS contract."""
        logger.info(f"Mock agent generating contract: {message}")

        # Create a basic ODCS contract structure
        contract = {
            "metadata": {
                "api_version": "1.0.0",
                "kind": "DataContract",
                "id": f"contract-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "version": "1.0.0",
                "status": "active",
                "description": f"Generated from: {message}",
                "tags": ["generated", "mock"],
                "owner": "development-team",
                "contact": "dev@company.com",
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": {"frequency": "daily", "cron": "0 2 * * *"},
                "timeout": 3600,
                "dependencies": {"in": [], "out": []},
            },
            "technical_ingestion": {
                "environment": {
                    "compute": "aws_glue",
                    "region": "eu-west-1",
                    "vpc": "vpc-prod-data",
                },
                "source": {
                    "type": "s3",
                    "bucket": "company-data",
                    "prefix": "data/",
                    "format": "parquet",
                },
                "target": {
                    "type": "redshift",
                    "cluster": "prod-analytics",
                    "database": "analytics_db",
                    "schema": "raw",
                    "table": "data_table",
                },
            },
            "functional_ingestion": {
                "environment": {
                    "execution_date": "${EXECUTION_DATE}",
                    "business_date": "${BUSINESS_DATE}",
                },
                "ingestion": {
                    "type": "snapshot",
                    "mode": "full",
                    "accept_empty": False,
                },
                "source": {
                    "file_pattern": "data_${BUSINESS_DATE}.parquet",
                    "partition_columns": ["business_date"],
                    "expected_records": "min:1000",
                },
                "target": {
                    "table_name": "data_table",
                    "write_mode": "overwrite",
                    "partition_by": ["business_date"],
                    "primary_key": ["id"],
                },
            },
        }

        # Create mock result
        class MockResult:
            def __init__(self, content, reason, validation_passed=True):
                self.content = content
                self.reason = reason
                self.validation_passed = validation_passed

        return MockResult(
            content=json.dumps(contract, indent=2),
            reason="Mock contract generated successfully",
            validation_passed=True,
        )

    def process_user_input(self, message: str, context: dict[str, Any]) -> Any:
        """Process user input and return response."""
        logger.info(f"Mock agent processing: {message}")

        class MockResponse:
            def __init__(self, message, source_documents=None):
                self.message = message
                self.source_documents = source_documents

        return MockResponse(
            message=(
                "I'm running in mock mode (development without AWS Bedrock). "
                "I can help you with:\n"
                "• Browsing and using templates\n"
                "• Managing your knowledge base\n"
                "• Editing DataContracts manually\n\n"
                "For full AI capabilities, please configure AWS Bedrock credentials."
            ),
            source_documents=None,
        )
