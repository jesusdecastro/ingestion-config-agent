"""
Unit tests for professional prompts.

Tests the system prompt generation and STOP instruction presence.
"""

import pytest
from backend.agent.professional_prompts import (
    get_editor_modification_prompt,
    get_professional_system_prompt,
    get_validation_feedback_prompt,
)


class TestProfessionalSystemPrompt:
    """Test cases for professional system prompt generation."""

    def test_prompt_generation_default_language(self):
        """Test that prompt is generated with default English language."""
        prompt = get_professional_system_prompt()

        assert isinstance(prompt, str)
        assert len(prompt) > 0
        assert "ODCS" in prompt
        assert "DataContract" in prompt

    def test_prompt_generation_spanish(self):
        """Test that prompt is generated with Spanish language."""
        prompt = get_professional_system_prompt(language="es")

        assert isinstance(prompt, str)
        assert "español" in prompt.lower()

    def test_prompt_generation_french(self):
        """Test that prompt is generated with French language."""
        prompt = get_professional_system_prompt(language="fr")

        assert isinstance(prompt, str)
        assert "français" in prompt.lower()

    def test_prompt_contains_core_sections(self):
        """Test that prompt contains all core sections."""
        prompt = get_professional_system_prompt()

        # Core sections
        assert "CORE MISSION" in prompt
        assert "COMMUNICATION STYLE" in prompt
        assert "KEY RESPONSIBILITIES" in prompt
        assert "TECHNICAL FOCUS AREAS" in prompt
        assert "AVAILABLE TOOLS" in prompt
        assert "RESPONSE STRUCTURE" in prompt

    def test_prompt_contains_workflow_sections(self):
        """Test that prompt contains workflow sections."""
        prompt = get_professional_system_prompt()

        assert "ODCS CREATION WORKFLOW" in prompt
        assert "EDITOR MODIFICATION PROTOCOL" in prompt
        assert "VALIDATION REQUIREMENT" in prompt

    def test_prompt_contains_stop_rules_section(self):
        """Test that prompt contains CRITICAL STOP RULES section."""
        prompt = get_professional_system_prompt()

        assert "CRITICAL STOP RULES" in prompt
        assert "READ CAREFULLY" in prompt

    def test_prompt_contains_mandatory_tool_call_behavior(self):
        """Test that prompt contains MANDATORY TOOL CALL BEHAVIOR section."""
        prompt = get_professional_system_prompt()

        assert "MANDATORY TOOL CALL BEHAVIOR" in prompt

    def test_prompt_contains_stop_generation_instruction(self):
        """Test that prompt explicitly instructs to STOP GENERATION."""
        prompt = get_professional_system_prompt()

        # Check for explicit STOP instructions
        assert "STOP GENERATION IMMEDIATELY" in prompt
        assert "STOP GENERATION NOW" in prompt or "MUST STOP NOW" in prompt

    def test_prompt_contains_exactly_once_rule(self):
        """Test that prompt contains 'Call tool EXACTLY ONCE' rule."""
        prompt = get_professional_system_prompt()

        assert "EXACTLY ONCE" in prompt
        assert "ONE CALL ONLY" in prompt or "ONCE ONLY" in prompt

    def test_prompt_contains_do_not_continue_rule(self):
        """Test that prompt contains 'Do not continue after tool returns' rule."""
        prompt = get_professional_system_prompt()

        assert "Do NOT continue" in prompt or "do not continue" in prompt
        assert "after calling the tool" in prompt or "after tool" in prompt

    def test_prompt_contains_stop_signals_section(self):
        """Test that prompt contains STOP SIGNALS section."""
        prompt = get_professional_system_prompt()

        assert "STOP SIGNALS" in prompt
        assert "stop_generation" in prompt
        assert "STOP IMMEDIATELY" in prompt

    def test_prompt_contains_why_critical_explanation(self):
        """Test that prompt explains WHY stopping is critical."""
        prompt = get_professional_system_prompt()

        assert "WHY THIS IS CRITICAL" in prompt
        assert "infinite loop" in prompt.lower()

    def test_prompt_contains_correct_behavior_examples(self):
        """Test that prompt contains correct vs incorrect behavior examples."""
        prompt = get_professional_system_prompt()

        assert "CORRECT BEHAVIOR" in prompt
        assert "✅" in prompt  # Correct example marker
        assert "❌" in prompt  # Incorrect example marker
        assert "LOOP" in prompt  # Shows what to avoid

    def test_prompt_contains_validation_requirement(self):
        """Test that prompt requires validation before proposing."""
        prompt = get_professional_system_prompt()

        assert "ALWAYS validate" in prompt
        assert "validate_datacontract" in prompt
        assert "Never skip validation" in prompt

    def test_prompt_contains_update_editor_content_requirement(self):
        """Test that prompt requires calling update_editor_content tool."""
        prompt = get_professional_system_prompt()

        assert "update_editor_content" in prompt
        assert "ALWAYS call update_editor_content" in prompt

    def test_prompt_contains_stop_after_tool_call_rule(self):
        """Test that prompt explicitly says to stop after calling tool."""
        prompt = get_professional_system_prompt()

        assert "ALWAYS STOP after calling update_editor_content" in prompt
        assert "do not continue generation" in prompt

    def test_prompt_contains_no_exceptions_rule(self):
        """Test that prompt says 'no exceptions' for the STOP rule."""
        prompt = get_professional_system_prompt()

        assert "no exceptions" in prompt

    def test_prompt_warning_emoji_present(self):
        """Test that prompt uses warning emoji for critical sections."""
        prompt = get_professional_system_prompt()

        assert "⚠️" in prompt

    def test_prompt_length_reasonable(self):
        """Test that prompt is not excessively long."""
        prompt = get_professional_system_prompt()

        # Should be substantial but not excessive (< 10000 chars)
        assert 1000 < len(prompt) < 10000

    def test_prompt_contains_tool_return_value_instruction(self):
        """Test that prompt mentions tool return value as stop signal."""
        prompt = get_professional_system_prompt()

        assert 'stop_generation": True' in prompt or "stop_generation: True" in prompt

    def test_prompt_multiple_stop_emphasis(self):
        """Test that prompt emphasizes STOP multiple times."""
        prompt = get_professional_system_prompt()

        # Count occurrences of STOP (should appear multiple times)
        stop_count = prompt.count("STOP")
        assert stop_count >= 5, f"STOP appears only {stop_count} times, expected >= 5"

    def test_prompt_contains_infinite_loop_warning(self):
        """Test that prompt warns about infinite loops."""
        prompt = get_professional_system_prompt()

        assert "infinite loop" in prompt.lower()
        assert "multiple times" in prompt.lower()

    def test_prompt_contains_user_approval_mention(self):
        """Test that prompt mentions user approval via UI."""
        prompt = get_professional_system_prompt()

        assert "user approval" in prompt.lower() or "user review" in prompt.lower()
        assert "Accept" in prompt or "button" in prompt.lower()


class TestEditorModificationPrompt:
    """Test cases for editor modification prompt."""

    def test_editor_modification_prompt_generation(self):
        """Test that editor modification prompt is generated."""
        prompt = get_editor_modification_prompt()

        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_editor_modification_contains_guidelines(self):
        """Test that prompt contains modification guidelines."""
        prompt = get_editor_modification_prompt()

        assert "EDITOR MODIFICATION GUIDELINES" in prompt
        assert "Parse" in prompt
        assert "Validate" in prompt
        assert "update_editor_content" in prompt

    def test_editor_modification_contains_example(self):
        """Test that prompt contains example modification flow."""
        prompt = get_editor_modification_prompt()

        assert "Example modification flow" in prompt
        assert "User:" in prompt
        assert "Agent:" in prompt


class TestValidationFeedbackPrompt:
    """Test cases for validation feedback prompt."""

    def test_validation_feedback_prompt_generation(self):
        """Test that validation feedback prompt is generated."""
        prompt = get_validation_feedback_prompt()

        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_validation_feedback_contains_guidelines(self):
        """Test that prompt contains validation guidelines."""
        prompt = get_validation_feedback_prompt()

        assert "VALIDATION FEEDBACK GUIDELINES" in prompt
        assert "errors" in prompt.lower()
        assert "warnings" in prompt.lower()

    def test_validation_feedback_contains_format(self):
        """Test that prompt contains feedback format."""
        prompt = get_validation_feedback_prompt()

        assert "✅" in prompt  # Valid fields marker
        assert "❌" in prompt  # Errors marker
        assert "⚠️" in prompt  # Warnings marker


class TestPromptIntegration:
    """Integration tests for prompt system."""

    def test_all_prompts_generate_successfully(self):
        """Test that all prompts can be generated without errors."""
        system_prompt = get_professional_system_prompt()
        editor_prompt = get_editor_modification_prompt()
        validation_prompt = get_validation_feedback_prompt()

        assert all([system_prompt, editor_prompt, validation_prompt])

    def test_prompts_are_distinct(self):
        """Test that different prompts have distinct content."""
        system_prompt = get_professional_system_prompt()
        editor_prompt = get_editor_modification_prompt()
        validation_prompt = get_validation_feedback_prompt()

        # Each should have unique content
        assert system_prompt != editor_prompt
        assert system_prompt != validation_prompt
        assert editor_prompt != validation_prompt

    def test_system_prompt_with_all_languages(self):
        """Test that system prompt works with all supported languages."""
        languages = ["en", "es", "fr"]

        for lang in languages:
            prompt = get_professional_system_prompt(language=lang)
            assert isinstance(prompt, str)
            assert len(prompt) > 0
            # Core content should be present regardless of language
            assert "ODCS" in prompt
            assert "STOP" in prompt


class TestPromptStopInstructionDetails:
    """Detailed tests for STOP instruction content."""

    def test_stop_instruction_uses_strong_language(self):
        """Test that STOP instructions use strong, clear language."""
        prompt = get_professional_system_prompt()

        # Strong language markers
        strong_words = ["MANDATORY", "CRITICAL", "MUST", "NEVER", "ALWAYS"]
        found_strong_words = [word for word in strong_words if word in prompt]

        assert (
            len(found_strong_words) >= 3
        ), f"Expected at least 3 strong words, found: {found_strong_words}"

    def test_stop_instruction_numbered_list(self):
        """Test that MANDATORY TOOL CALL BEHAVIOR has numbered list."""
        prompt = get_professional_system_prompt()

        # Should have numbered instructions
        assert "1." in prompt
        assert "2." in prompt
        assert "3." in prompt
        assert "4." in prompt
        assert "5." in prompt

    def test_stop_instruction_visual_markers(self):
        """Test that STOP instructions use visual markers for emphasis."""
        prompt = get_professional_system_prompt()

        # Visual emphasis markers
        assert "**" in prompt  # Bold markdown
        assert "⚠️" in prompt  # Warning emoji

    def test_stop_instruction_explains_consequences(self):
        """Test that prompt explains consequences of not stopping."""
        prompt = get_professional_system_prompt()

        # Should explain what happens if agent doesn't stop
        assert "infinite loop" in prompt.lower()
        assert "waste" in prompt.lower() or "delay" in prompt.lower()

    def test_stop_instruction_provides_clear_workflow(self):
        """Test that prompt provides clear workflow with STOP at end."""
        prompt = get_professional_system_prompt()

        # Should show workflow ending with STOP
        assert "→" in prompt or "->" in prompt  # Workflow arrows
        assert "STOP" in prompt

    def test_stop_instruction_mentions_tool_response(self):
        """Test that prompt mentions checking tool response for stop signal."""
        prompt = get_professional_system_prompt()

        assert "tool returns" in prompt.lower()
        assert "success" in prompt.lower()
        assert "stop_generation" in prompt


class TestPromptConsistency:
    """Test consistency across prompt sections."""

    def test_tool_name_consistency(self):
        """Test that tool name is consistent throughout prompt."""
        prompt = get_professional_system_prompt()

        # Tool should be referenced consistently
        assert "update_editor_content" in prompt
        # Count occurrences - should appear multiple times
        count = prompt.count("update_editor_content")
        assert count >= 5, f"Tool name appears only {count} times"

    def test_validation_tool_consistency(self):
        """Test that validation tool name is consistent."""
        prompt = get_professional_system_prompt()

        assert "validate_datacontract" in prompt
        count = prompt.count("validate_datacontract")
        assert count >= 3, f"Validation tool appears only {count} times"

    def test_stop_message_consistency(self):
        """Test that STOP messages are consistent."""
        prompt = get_professional_system_prompt()

        # Should use consistent STOP terminology
        assert "STOP GENERATION" in prompt or "STOP NOW" in prompt
        assert "IMMEDIATELY" in prompt


class TestPromptRegressionPrevention:
    """Tests to prevent regression of the infinite loop bug."""

    def test_prompt_explicitly_forbids_multiple_calls(self):
        """Test that prompt explicitly forbids calling tool multiple times."""
        prompt = get_professional_system_prompt()

        # Must explicitly say not to call multiple times
        assert "Do NOT call the tool multiple times" in prompt or (
            "multiple times" in prompt and "NOT" in prompt
        )

    def test_prompt_explicitly_forbids_continued_generation(self):
        """Test that prompt explicitly forbids continuing after tool call."""
        prompt = get_professional_system_prompt()

        # Must explicitly say not to continue
        assert "Do NOT continue" in prompt
        assert "after calling the tool" in prompt or "after tool" in prompt

    def test_prompt_explicitly_requires_immediate_stop(self):
        """Test that prompt requires IMMEDIATE stop, not eventual stop."""
        prompt = get_professional_system_prompt()

        assert "IMMEDIATELY" in prompt
        assert "STOP" in prompt

    def test_prompt_links_tool_success_to_stop(self):
        """Test that prompt links tool success response to stopping."""
        prompt = get_professional_system_prompt()

        # Should mention that success means stop
        assert "success" in prompt.lower()
        assert "stop" in prompt.lower()
        # Should be in same section
        success_index = prompt.lower().find("success")
        stop_index = prompt.lower().find("stop", success_index)
        assert (
            0 < stop_index - success_index < 500
        ), "success and stop should be mentioned close together"

    def test_prompt_warns_about_infinite_loops_explicitly(self):
        """Test that prompt explicitly warns about infinite loops."""
        prompt = get_professional_system_prompt()

        assert "infinite loop" in prompt.lower()
        # Should be in context of multiple tool calls
        loop_index = prompt.lower().find("infinite loop")
        context = prompt[max(0, loop_index - 200) : loop_index + 200]
        assert "multiple" in context.lower() or "tool" in context.lower()
