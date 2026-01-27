#!/usr/bin/env python3
"""
Demo script for LocalVersionStorage functionality.

This script demonstrates version history and rollback capabilities
for DataContracts using the LocalVersionStorage implementation.
"""

import tempfile
import shutil
from pathlib import Path

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from odcs_agent.storage.local import LocalFileStorage
from odcs_agent.storage.version_storage import LocalVersionStorage
from odcs_agent.models.odcs_models import (
    DataContract,
    ContractMetadata,
    SchedulingConfig,
    TechnicalIngestion,
    FunctionalIngestion
)


def create_sample_contract(version: str = "1.0.0", description: str = "Sample contract") -> DataContract:
    """Create a sample DataContract for demonstration."""
    return DataContract(
        metadata=ContractMetadata(
            api_version="v1",
            kind="DataContract",
            id="demo-contract",
            version=version,
            status="active",
            description=description,
            owner="demo-team",
            contact="demo@example.com"
        ),
        scheduling=SchedulingConfig(
            scheduler="airflow",
            schedule={"cron": "0 0 * * *"}
        ),
        technical_ingestion=TechnicalIngestion(
            environment={"type": "production"},
            source={"system": "sql_server", "database": "source_db"},
            target={"system": "s3", "bucket": "target-bucket"}
        ),
        functional_ingestion=FunctionalIngestion(
            environment={"type": "production"},
            ingestion={"type": "snapshot", "mode": "full"},
            source={"table": "source_table"},
            target={"table": "target_table"}
        )
    )


def main():
    """Run the version storage demonstration."""
    print("🔄 LocalVersionStorage Demo")
    print("=" * 50)

    # Create temporary directory for demo
    temp_dir = tempfile.mkdtemp()
    print(f"📁 Using temporary directory: {temp_dir}")

    try:
        # Initialize storage
        file_storage = LocalFileStorage(temp_dir)
        version_storage = LocalVersionStorage(file_storage)

        contract_id = "demo-contract"

        # 1. Save initial version
        print("\n1️⃣ Saving initial version...")
        initial_contract = create_sample_contract("1.0.0", "Initial version of demo contract")
        version_1 = version_storage.save_version(
            contract_id,
            initial_contract,
            version_note="Initial contract creation"
        )
        print(f"   ✅ Saved version: {version_1}")

        # 2. Save updated version
        print("\n2️⃣ Saving updated version...")
        updated_contract = create_sample_contract("1.1.0", "Updated demo contract with improvements")
        # Modify scheduling
        updated_contract.scheduling.schedule = {"cron": "0 6 * * *"}  # Changed to 6 AM
        version_2 = version_storage.save_version(
            contract_id,
            updated_contract,
            version_note="Updated schedule and description"
        )
        print(f"   ✅ Saved version: {version_2}")

        # 3. Save another version with more changes
        print("\n3️⃣ Saving version with technical changes...")
        tech_contract = create_sample_contract("1.2.0", "Contract with technical improvements")
        tech_contract.scheduling.schedule = {"cron": "0 6 * * *"}
        tech_contract.technical_ingestion.source["database"] = "new_source_db"
        tech_contract.functional_ingestion.ingestion = {"type": "incremental", "mode": "delta"}
        version_3 = version_storage.save_version(
            contract_id,
            tech_contract,
            version_note="Updated source database and changed to incremental ingestion"
        )
        print(f"   ✅ Saved version: {version_3}")

        # 4. List all versions
        print("\n📋 Listing all versions (newest first):")
        versions = version_storage.list_versions(contract_id)
        for i, version in enumerate(versions, 1):
            print(f"   {i}. Version: {version['version_id'][:8]}...")
            print(f"      Timestamp: {version['timestamp']}")
            print(f"      Note: {version['note']}")
            print(f"      Contract Version: {version['contract_version']}")
            print(f"      Changes: {version['changes']['summary']}")
            if version['changes']['sections_modified']:
                print(f"      Modified Sections: {', '.join(version['changes']['sections_modified'])}")
            print()

        # 5. Load a specific version
        print(f"📖 Loading version {version_2[:8]}...")
        loaded_contract = version_storage.load_version(contract_id, version_2)
        print(f"   Contract Version: {loaded_contract.metadata.version}")
        print(f"   Description: {loaded_contract.metadata.description}")
        print(f"   Schedule: {loaded_contract.scheduling.schedule}")

        # 6. Demonstrate rollback
        print(f"\n⏪ Rolling back to version {version_1[:8]}...")
        version_storage.rollback_to_version(contract_id, version_1)
        print("   ✅ Rollback completed")

        # 7. Show versions after rollback
        print("\n📋 Versions after rollback:")
        versions_after_rollback = version_storage.list_versions(contract_id)
        print(f"   Total versions: {len(versions_after_rollback)}")
        
        latest_version = versions_after_rollback[0]
        print(f"   Latest version note: {latest_version['note']}")
        
        # Load the rolled-back contract
        rolled_back_contract = version_storage.load_version(contract_id, latest_version['version_id'])
        print(f"   Restored contract version: {rolled_back_contract.metadata.version}")
        print(f"   Restored description: {rolled_back_contract.metadata.description}")

        # 8. Show version history preservation
        print("\n🔍 Version history preservation:")
        print("   All original versions are still accessible:")
        for version in versions_after_rollback:
            contract = version_storage.load_version(contract_id, version['version_id'])
            print(f"   - {version['version_id'][:8]}: v{contract.metadata.version} - {contract.metadata.description[:30]}...")

        print("\n✨ Demo completed successfully!")

    except Exception as e:
        print(f"❌ Error during demo: {e}")
        raise

    finally:
        # Clean up
        shutil.rmtree(temp_dir, ignore_errors=True)
        print(f"🧹 Cleaned up temporary directory")


if __name__ == "__main__":
    main()