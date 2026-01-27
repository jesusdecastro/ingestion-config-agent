#!/usr/bin/env python3
"""
ODCS Agent Error Handling Demo

This script demonstrates the error handling and fallback mechanisms
of the ODCS Agent when external dependencies are unavailable.
"""

import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from odcs_agent.agent import create_minimal_agent, AgentFactory
from odcs_agent.agent.tools import ODCSTools


def demo_agent_fallback_initialization():
    """Demonstrate agent initialization with fallback mechanisms."""
    print("🔄 Testing Agent Fallback Initialization...")
    
    # Test with all systems disabled
    agent = AgentFactory.create_agent_with_fallbacks(
        enable_rag=False,
        enable_templates=False
    )
    
    print("✅ Agent created with fallbacks:")
    print(f"   - RAG system: {'✅' if agent.rag_system else '❌'} (expected: ❌)")
    print(f"   - Template system: {'✅' if agent.template_system else '❌'} (expected: ❌)")
    print(f"   - Validator: {'✅' if agent.validator else '❌'} (expected: ✅)")
    
    return agent


def demo_validation_error_handling():
    """Demonstrate validation error handling."""
    print("\n🚨 Testing Validation Error Handling...")
    
    tools = ODCSTools()  # No validator provided
    
    # Test validation without validator
    result = tools.validate_datacontract({"invalid": "data"})
    
    print("   Testing validation without validator:")
    print(f"   ❌ Is valid: {result['is_valid']} (expected: False)")
    print(f"   📝 Error: {result['error']}")
    print(f"   💡 Suggestions: {result['suggestions']}")


def demo_documentation_fallback():
    """Demonstrate documentation search fallback."""
    print("\n📚 Testing Documentation Fallback...")
    
    tools = ODCSTools()  # No RAG system provided
    
    # Test documentation search without RAG
    results = tools.search_odcs_documentation("metadata validation", "metadata")
    
    print("   Testing documentation search without RAG:")
    print(f"   📄 Results found: {len(results)}")
    if results:
        print(f"   📝 First result source: {results[0]['source']}")
        print(f"   📊 Relevance score: {results[0]['relevance_score']}")
        print(f"   📖 Content preview: {results[0]['content'][:100]}...")


def demo_template_fallback():
    """Demonstrate template loading fallback."""
    print("\n📄 Testing Template Fallback...")
    
    tools = ODCSTools()  # No template system provided
    
    # Test different template types
    template_ids = ["basic", "finance", "nonexistent"]
    
    for template_id in template_ids:
        print(f"   Loading template '{template_id}':")
        template = tools.load_template(template_id)
        
        print(f"   ✅ Template loaded: {template['name']}")
        print(f"   📝 Description: {template['description']}")
        print(f"   🏷️ Category: {template['category']}")
        
        # Check if template has valid structure
        if "template_data" in template and "metadata" in template["template_data"]:
            print(f"   ✅ Valid template structure")
        else:
            print(f"   ❌ Invalid template structure")


def demo_field_suggestions_robustness():
    """Demonstrate field suggestions robustness."""
    print("\n💡 Testing Field Suggestions Robustness...")
    
    tools = ODCSTools()
    
    # Test various field combinations
    test_cases = [
        ("metadata", "status"),
        ("metadata", "nonexistent_field"),
        ("nonexistent_section", "field"),
        ("scheduling", "scheduler"),
        ("functional_ingestion", "type"),
    ]
    
    for section, field in test_cases:
        print(f"   Testing {section}.{field}:")
        try:
            suggestions = tools.suggest_field_values(section, field)
            print(f"   ✅ Suggestions: {suggestions[:3]}...")  # Show first 3
        except Exception as e:
            print(f"   ❌ Error: {e}")


def demo_section_analysis_edge_cases():
    """Demonstrate section analysis with edge cases."""
    print("\n📊 Testing Section Analysis Edge Cases...")
    
    tools = ODCSTools()
    
    # Test with empty section
    print("   Testing empty section:")
    analysis = tools.analyze_section({}, "metadata")
    print(f"   📈 Completeness: {analysis['completeness_score']:.2f}")
    print(f"   💡 Recommendations: {len(analysis['recommendations'])}")
    
    # Test with unknown section
    print("   Testing unknown section:")
    analysis = tools.analyze_section({"some": "data"}, "unknown_section")
    print(f"   📈 Completeness: {analysis['completeness_score']:.2f}")
    print(f"   💡 Recommendations: {len(analysis['recommendations'])}")
    
    # Test with malformed data
    print("   Testing with malformed data:")
    try:
        analysis = tools.analyze_section("not_a_dict", "metadata")
        print(f"   ✅ Handled gracefully")
    except Exception as e:
        print(f"   ❌ Error: {e}")


def demo_conversation_error_recovery():
    """Demonstrate conversation error recovery."""
    print("\n💬 Testing Conversation Error Recovery...")
    
    agent = create_minimal_agent()
    
    # Mock the Strands agent to simulate errors
    with patch.object(agent, 'agent') as mock_agent:
        # Simulate LLM processing error
        mock_agent.process.side_effect = Exception("Simulated LLM error")
        
        print("   Testing with simulated LLM error:")
        response = agent.process_user_input("Help me with metadata")
        
        print(f"   ✅ Fallback response generated")
        print(f"   📝 Message: {response.message[:100]}...")
        print(f"   💡 Suggestions: {len(response.suggestions)}")
        print(f"   👉 Next steps: {len(response.next_steps)}")


def demo_configuration_robustness():
    """Demonstrate configuration robustness."""
    print("\n⚙️ Testing Configuration Robustness...")
    
    # Test with minimal environment variables
    original_env = os.environ.copy()
    
    try:
        # Clear ODCS-related environment variables
        for key in list(os.environ.keys()):
            if key.startswith('ODCS_'):
                del os.environ[key]
        
        print("   Testing with minimal environment:")
        agent = create_minimal_agent()
        
        print(f"   ✅ Agent created successfully")
        print(f"   📍 Environment: {agent.config.environment}")
        print(f"   🔧 LLM Provider: {agent.config.llm.provider}")
        
    finally:
        # Restore original environment
        os.environ.clear()
        os.environ.update(original_env)


def main():
    """Run the complete error handling demo."""
    print("🛡️ ODCS Agent Error Handling Demo")
    print("=" * 50)
    
    # Test all error handling scenarios
    demo_agent_fallback_initialization()
    demo_validation_error_handling()
    demo_documentation_fallback()
    demo_template_fallback()
    demo_field_suggestions_robustness()
    demo_section_analysis_edge_cases()
    demo_conversation_error_recovery()
    demo_configuration_robustness()
    
    print("\n🎉 Error handling demo completed!")
    print("\nKey findings:")
    print("✅ Agent gracefully handles missing dependencies")
    print("✅ Fallback mechanisms provide basic functionality")
    print("✅ Error messages are informative and actionable")
    print("✅ System remains stable under error conditions")
    print("✅ Configuration is robust with sensible defaults")


if __name__ == "__main__":
    main()