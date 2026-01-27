#!/usr/bin/env python3
"""
ODCS Agent Demo

This script demonstrates the basic functionality of the ODCS Agent
including validation, contextual help, and conversation handling.
"""

import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from odcs_agent.agent import create_minimal_agent
from odcs_agent.models import ODCSSection


def demo_agent_initialization():
    """Demonstrate agent initialization."""
    print("🚀 Initializing ODCS Agent...")
    
    try:
        agent = create_minimal_agent()
        print("✅ Agent initialized successfully!")
        print(f"   - Config environment: {agent.config.environment}")
        print(f"   - LLM provider: {agent.config.llm.provider}")
        print(f"   - Model ID: {agent.config.llm.model_id}")
        return agent
    except Exception as e:
        print(f"❌ Agent initialization failed: {e}")
        return None


def demo_validation():
    """Demonstrate DataContract validation."""
    print("\n📋 Testing DataContract Validation...")
    
    agent = create_minimal_agent()
    
    # Valid metadata example
    valid_metadata = {
        "api_version": "1.0.0",
        "kind": "DataContract",
        "id": "customer-analytics-v1",
        "version": "1.0.0",
        "status": "draft",
        "description": "Customer analytics data contract for marketing insights",
        "tags": ["customer", "analytics", "marketing"],
        "owner": "data-engineering-team",
        "contact": "data-eng@company.com"
    }
    
    print("   Testing valid metadata...")
    result = agent.validate_section(ODCSSection.METADATA, valid_metadata)
    if result.is_valid:
        print("   ✅ Valid metadata passed validation")
    else:
        print(f"   ❌ Validation failed: {result.errors}")
    
    # Invalid metadata example
    invalid_metadata = {
        "api_version": "invalid-version",
        "kind": "DataContract",
        "id": "",  # Empty ID
        # Missing required fields
    }
    
    print("   Testing invalid metadata...")
    result = agent.validate_section(ODCSSection.METADATA, invalid_metadata)
    if not result.is_valid:
        print("   ✅ Invalid metadata correctly rejected")
        print(f"   📝 Errors found: {len(result.errors)}")
        for error in result.errors[:2]:  # Show first 2 errors
            print(f"      - {error.field}: {error.message}")
    else:
        print("   ❌ Invalid metadata incorrectly passed validation")


def demo_contextual_help():
    """Demonstrate contextual help functionality."""
    print("\n❓ Testing Contextual Help...")
    
    agent = create_minimal_agent()
    
    # Test help for different fields
    help_examples = [
        ("metadata", "api_version"),
        ("metadata", "status"),
        ("scheduling", "scheduler"),
        ("functional_ingestion", "type"),
    ]
    
    for section, field in help_examples:
        help_text = agent.get_contextual_help(section, field)
        print(f"   📖 Help for {section}.{field}:")
        print(f"      {help_text[:100]}...")


def demo_tools_functionality():
    """Demonstrate ODCS tools functionality."""
    print("\n🔧 Testing ODCS Tools...")
    
    from odcs_agent.agent.tools import ODCSTools
    
    tools = ODCSTools()
    
    # Test field suggestions
    print("   Testing field value suggestions...")
    suggestions = tools.suggest_field_values("metadata", "status")
    print(f"   💡 Suggestions for metadata.status: {suggestions}")
    
    # Test template loading (fallback)
    print("   Testing template loading...")
    template = tools.load_template("basic")
    print(f"   📄 Loaded template: {template['name']}")
    print(f"      Description: {template['description']}")
    
    # Test documentation search (fallback)
    print("   Testing documentation search...")
    docs = tools.search_odcs_documentation("metadata fields", "metadata")
    if docs:
        print(f"   📚 Found {len(docs)} documentation results")
        print(f"      First result: {docs[0]['content'][:100]}...")


def demo_section_analysis():
    """Demonstrate section analysis functionality."""
    print("\n📊 Testing Section Analysis...")
    
    from odcs_agent.agent.tools import ODCSTools
    
    tools = ODCSTools()
    
    # Analyze a complete metadata section
    metadata_section = {
        "api_version": "1.0.0",
        "kind": "DataContract",
        "id": "sales-data-v1",
        "version": "1.0.0",
        "status": "active",
        "description": "Sales data contract for revenue analytics",
        "tags": ["sales", "revenue", "analytics"],
        "owner": "sales-analytics-team",
        "contact": "sales-analytics@company.com"
    }
    
    analysis = tools.analyze_section(metadata_section, "metadata")
    
    print(f"   📈 Completeness Score: {analysis['completeness_score']:.2f}")
    print(f"   💡 Recommendations: {len(analysis['recommendations'])}")
    for rec in analysis['recommendations'][:2]:
        print(f"      - {rec}")
    
    print(f"   ⭐ Best Practices: {len(analysis['best_practices'])}")
    for practice in analysis['best_practices'][:2]:
        print(f"      - {practice}")


def demo_conversation_context():
    """Demonstrate conversation context management."""
    print("\n💬 Testing Conversation Context...")
    
    agent = create_minimal_agent()
    
    # Simulate conversation context
    print("   Setting up conversation context...")
    context = {
        "current_section": "metadata",
        "datacontract": {
            "metadata": {
                "id": "test-contract",
                "status": "draft"
            }
        }
    }
    
    agent._update_context(context)
    
    print(f"   📍 Current section: {agent.current_section}")
    print(f"   📋 DataContract progress: {list(agent.current_datacontract.keys())}")
    
    # Generate contextual suggestions
    suggestions = agent._generate_contextual_suggestions()
    print(f"   💡 Contextual suggestions: {suggestions[:2]}")
    
    # Generate next steps
    next_steps = agent._generate_next_steps()
    print(f"   👉 Next steps: {next_steps[:2]}")


def main():
    """Run the complete demo."""
    print("🎯 ODCS Agent Demo")
    print("=" * 50)
    
    # Check if agent can be initialized
    agent = demo_agent_initialization()
    if not agent:
        print("❌ Cannot proceed without agent initialization")
        return
    
    # Run all demos
    demo_validation()
    demo_contextual_help()
    demo_tools_functionality()
    demo_section_analysis()
    demo_conversation_context()
    
    print("\n🎉 Demo completed successfully!")
    print("\nNext steps:")
    print("- Integrate with Streamlit interface")
    print("- Add RAG system for enhanced documentation")
    print("- Implement template management system")
    print("- Deploy to AWS with Bedrock integration")


if __name__ == "__main__":
    main()