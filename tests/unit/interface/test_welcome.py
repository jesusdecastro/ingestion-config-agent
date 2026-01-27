"""
Unit tests for welcome screen component.

Tests the welcome screen functionality, experience level selection,
and UI rendering with proper accessibility and design system compliance.
"""

import pytest
from unittest.mock import patch, MagicMock
import streamlit as st
from src.odcs_agent.interface.components.welcome import (
    render_welcome_screen,
    _render_experience_card,
    _apply_welcome_styles
)
from src.odcs_agent.models.system_models import ExperienceLevel


class TestWelcomeScreen:
    """Test suite for welcome screen component."""

    def setup_method(self):
        """Set up test environment before each test."""
        # Clear any existing session state
        if hasattr(st, 'session_state'):
            st.session_state.clear()

    @patch('streamlit.markdown')
    @patch('streamlit.columns')
    @patch('streamlit.expander')
    def test_render_welcome_screen_structure(self, mock_expander, mock_columns, mock_markdown):
        """Test that welcome screen renders all required sections."""
        # Mock columns to return mock column objects
        mock_col1, mock_col2, mock_col3 = MagicMock(), MagicMock(), MagicMock()
        mock_columns.return_value = [mock_col1, mock_col2, mock_col3]
        
        # Mock expander context manager
        mock_expander.return_value.__enter__ = MagicMock()
        mock_expander.return_value.__exit__ = MagicMock()
        
        with patch('src.odcs_agent.interface.components.welcome._render_experience_card') as mock_card:
            mock_card.return_value = False  # No card selected
            
            result = render_welcome_screen()
            
            # Verify structure elements are rendered
            assert mock_markdown.call_count >= 4  # Hero, value prop, experience section, footer
            assert mock_columns.called
            assert mock_expander.call_count == 2  # Two FAQ sections
            assert result is None  # No selection made

    @patch('streamlit.markdown')
    @patch('streamlit.columns')
    @patch('streamlit.expander')
    def test_render_welcome_screen_beginner_selection(self, mock_expander, mock_columns, mock_markdown):
        """Test beginner experience level selection."""
        mock_col1, mock_col2, mock_col3 = MagicMock(), MagicMock(), MagicMock()
        mock_columns.return_value = [mock_col1, mock_col2, mock_col3]
        
        mock_expander.return_value.__enter__ = MagicMock()
        mock_expander.return_value.__exit__ = MagicMock()
        
        with patch('src.odcs_agent.interface.components.welcome._render_experience_card') as mock_card:
            # Mock beginner card selection
            mock_card.side_effect = [True, False, False]  # First card (beginner) selected
            
            result = render_welcome_screen()
            
            assert result == ExperienceLevel.BEGINNER
            assert mock_card.call_count == 3  # All three cards rendered

    @patch('streamlit.markdown')
    @patch('streamlit.columns')
    @patch('streamlit.expander')
    def test_render_welcome_screen_intermediate_selection(self, mock_expander, mock_columns, mock_markdown):
        """Test intermediate experience level selection."""
        mock_col1, mock_col2, mock_col3 = MagicMock(), MagicMock(), MagicMock()
        mock_columns.return_value = [mock_col1, mock_col2, mock_col3]
        
        mock_expander.return_value.__enter__ = MagicMock()
        mock_expander.return_value.__exit__ = MagicMock()
        
        with patch('src.odcs_agent.interface.components.welcome._render_experience_card') as mock_card:
            # Mock intermediate card selection
            mock_card.side_effect = [False, True, False]  # Second card (intermediate) selected
            
            result = render_welcome_screen()
            
            assert result == ExperienceLevel.INTERMEDIATE

    @patch('streamlit.markdown')
    @patch('streamlit.columns')
    @patch('streamlit.expander')
    def test_render_welcome_screen_advanced_selection(self, mock_expander, mock_columns, mock_markdown):
        """Test advanced experience level selection."""
        mock_col1, mock_col2, mock_col3 = MagicMock(), MagicMock(), MagicMock()
        mock_columns.return_value = [mock_col1, mock_col2, mock_col3]
        
        mock_expander.return_value.__enter__ = MagicMock()
        mock_expander.return_value.__exit__ = MagicMock()
        
        with patch('src.odcs_agent.interface.components.welcome._render_experience_card') as mock_card:
            # Mock advanced card selection
            mock_card.side_effect = [False, False, True]  # Third card (advanced) selected
            
            result = render_welcome_screen()
            
            assert result == ExperienceLevel.ADVANCED

    @patch('streamlit.markdown')
    @patch('streamlit.button')
    def test_render_experience_card_basic(self, mock_button, mock_markdown):
        """Test basic experience card rendering."""
        mock_button.return_value = False
        
        result = _render_experience_card(
            level=ExperienceLevel.BEGINNER,
            icon="🌱",
            title="Beginner",
            description="New to ODCS",
            features=["Step-by-step guidance", "Detailed explanations"],
            recommended=False
        )
        
        assert result is False
        assert mock_markdown.called
        assert mock_button.called
        
        # Verify button was called with correct parameters
        mock_button.assert_called_once()
        call_args = mock_button.call_args
        assert "Choose Beginner" in call_args[0]
        assert call_args[1]['use_container_width'] is True
        assert call_args[1]['type'] == "secondary"

    @patch('streamlit.markdown')
    @patch('streamlit.button')
    def test_render_experience_card_recommended(self, mock_button, mock_markdown):
        """Test recommended experience card rendering."""
        mock_button.return_value = True
        
        result = _render_experience_card(
            level=ExperienceLevel.BEGINNER,
            icon="🌱",
            title="Beginner",
            description="New to ODCS",
            features=["Step-by-step guidance"],
            recommended=True
        )
        
        assert result is True
        
        # Verify button was called with primary type for recommended
        call_args = mock_button.call_args
        assert call_args[1]['type'] == "primary"

    @patch('streamlit.markdown')
    @patch('streamlit.button')
    def test_render_experience_card_features_rendering(self, mock_button, mock_markdown):
        """Test that features are properly rendered in experience card."""
        mock_button.return_value = False
        
        features = ["Feature 1", "Feature 2", "Feature 3"]
        
        _render_experience_card(
            level=ExperienceLevel.INTERMEDIATE,
            icon="🌿",
            title="Intermediate",
            description="Some experience",
            features=features,
            recommended=False
        )
        
        # Verify markdown was called with card HTML
        assert mock_markdown.called
        card_html = mock_markdown.call_args[0][0]
        
        # Check that all features are included in the HTML
        for feature in features:
            assert f"✓ {feature}" in card_html

    @patch('streamlit.markdown')
    @patch('streamlit.button')
    def test_render_experience_card_unique_keys(self, mock_button, mock_markdown):
        """Test that experience cards have unique keys."""
        mock_button.return_value = False
        
        # Render cards for different levels
        _render_experience_card(
            level=ExperienceLevel.BEGINNER,
            icon="🌱",
            title="Beginner",
            description="New to ODCS",
            features=["Feature 1"],
            recommended=False
        )
        
        _render_experience_card(
            level=ExperienceLevel.ADVANCED,
            icon="🌳",
            title="Advanced",
            description="Expert",
            features=["Feature 1"],
            recommended=False
        )
        
        # Verify buttons were called with different keys
        assert mock_button.call_count == 2
        
        first_call_key = mock_button.call_args_list[0][1]['key']
        second_call_key = mock_button.call_args_list[1][1]['key']
        
        assert first_call_key != second_call_key
        assert "beginner" in first_call_key
        assert "advanced" in second_call_key

    @patch('streamlit.markdown')
    def test_apply_welcome_styles(self, mock_markdown):
        """Test that welcome styles are applied correctly."""
        _apply_welcome_styles()
        
        assert mock_markdown.called
        
        # Get the CSS content
        css_content = mock_markdown.call_args[0][0]
        
        # Verify key CSS elements are present
        assert ":root {" in css_content
        assert "--primary-blue: #007AFF;" in css_content
        assert "--spacing-xs: 4px;" in css_content
        assert ".welcome-hero {" in css_content
        assert ".experience-card {" in css_content
        assert "@media (max-width: 768px)" in css_content
        assert "@media (prefers-reduced-motion: reduce)" in css_content

    def test_experience_card_accessibility_attributes(self):
        """Test that experience cards have proper accessibility attributes."""
        with patch('streamlit.markdown') as mock_markdown, \
             patch('streamlit.button') as mock_button:
            
            mock_button.return_value = False
            
            _render_experience_card(
                level=ExperienceLevel.BEGINNER,
                icon="🌱",
                title="Beginner",
                description="New to ODCS",
                features=["Feature 1"],
                recommended=False
            )
            
            # Verify button has help text
            call_args = mock_button.call_args
            assert 'help' in call_args[1]
            assert "Select Beginner experience level" in call_args[1]['help']

    def test_css_design_system_variables(self):
        """Test that CSS includes proper design system variables."""
        with patch('streamlit.markdown') as mock_markdown:
            _apply_welcome_styles()
            
            css_content = mock_markdown.call_args[0][0]
            
            # Test color system
            assert "--primary-blue: #007AFF;" in css_content
            assert "--text-primary: #000000;" in css_content
            
            # Test spacing system (8pt grid)
            assert "--spacing-xs: 4px;" in css_content
            assert "--spacing-sm: 8px;" in css_content
            assert "--spacing-md: 16px;" in css_content
            
            # Test typography scale
            assert "--font-size-hero: 40px;" in css_content
            assert "--font-size-xl: 24px;" in css_content
            
            # Test accessibility features
            assert "prefers-reduced-motion" in css_content
            assert "prefers-contrast: high" in css_content

    def test_responsive_design_breakpoints(self):
        """Test that CSS includes responsive design breakpoints."""
        with patch('streamlit.markdown') as mock_markdown:
            _apply_welcome_styles()
            
            css_content = mock_markdown.call_args[0][0]
            
            # Test mobile breakpoint
            assert "@media (max-width: 768px)" in css_content
            
            # Test mobile-specific styles
            assert "grid-template-columns: 1fr;" in css_content
            assert "padding-left: var(--spacing-md);" in css_content

    def test_wcag_compliance_features(self):
        """Test that CSS includes WCAG compliance features."""
        with patch('streamlit.markdown') as mock_markdown:
            _apply_welcome_styles()
            
            css_content = mock_markdown.call_args[0][0]
            
            # Test contrast ratios mentioned in comments
            assert "4.5:1 contrast on white" in css_content
            assert "21:1 contrast ratio" in css_content
            
            # Test focus indicators
            assert "outline: 2px solid var(--primary-blue)" in css_content
            assert "outline-offset: 2px" in css_content
            
            # Test high contrast support
            assert "border-width: 3px;" in css_content


class TestWelcomeScreenIntegration:
    """Integration tests for welcome screen component."""

    def test_full_welcome_flow_no_selection(self):
        """Test complete welcome screen flow with no selection."""
        with patch('streamlit.markdown'), \
             patch('streamlit.columns') as mock_columns, \
             patch('streamlit.expander'), \
             patch('src.odcs_agent.interface.components.welcome._render_experience_card') as mock_card:
            
            mock_columns.return_value = [MagicMock(), MagicMock(), MagicMock()]
            mock_card.return_value = False
            
            result = render_welcome_screen()
            
            assert result is None
            assert mock_card.call_count == 3

    def test_full_welcome_flow_with_selection(self):
        """Test complete welcome screen flow with selection."""
        with patch('streamlit.markdown'), \
             patch('streamlit.columns') as mock_columns, \
             patch('streamlit.expander'), \
             patch('src.odcs_agent.interface.components.welcome._render_experience_card') as mock_card:
            
            mock_columns.return_value = [MagicMock(), MagicMock(), MagicMock()]
            mock_card.side_effect = [False, True, False]  # Intermediate selected
            
            result = render_welcome_screen()
            
            assert result == ExperienceLevel.INTERMEDIATE