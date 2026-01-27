"""
Welcome screen component for ODCS Agent Guide.

Implements a world-class welcome interface following Apple's Human Interface Guidelines
and modern UI/UX best practices with accessibility, color theory, and usability principles.
"""

from typing import Optional
import streamlit as st
from ...models.system_models import ExperienceLevel


def render_welcome_screen() -> Optional[ExperienceLevel]:
    """
    Render a world-class welcome screen with immediate loading and animations.

    Returns:
        Selected experience level or None if not selected yet.
    """
    # Add logging
    import logging
    logger = logging.getLogger(__name__)
    logger.info("Rendering welcome screen")

    # Apply world-class CSS styling with animations
    _apply_welcome_styles()

    # Hero section with animated entrance
    st.markdown("""
    <div class="welcome-hero animate-fade-in">
        <h1 class="hero-title">ODCS Agent</h1>
        <p class="hero-subtitle">AI-powered DataContract creation</p>
        <div class="loading-bar">
            <div class="loading-progress"></div>
        </div>
        <p class="status-text">✅ Ready</p>
    </div>
    """, unsafe_allow_html=True)

    # Value proposition with clear benefits
    st.markdown("""
    <div class="value-proposition">
        <div class="benefit-grid">
            <div class="benefit-item">
                <div class="benefit-text">
                    <strong>Fast Creation</strong><br>
                    Create DataContracts in minutes with AI assistance
                </div>
            </div>
            <div class="benefit-item">
                <div class="benefit-text">
                    <strong>Smart Guidance</strong><br>
                    Real-time validation and intelligent suggestions
                </div>
            </div>
            <div class="benefit-item">
                <div class="benefit-text">
                    <strong>Always Valid</strong><br>
                    Pydantic validation ensures ODCS compliance
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Experience level selection with functional buttons
    st.markdown("""
    <div class="experience-section">
        <h2 class="section-title">Choose Your Experience Level</h2>
        <p class="section-subtitle">We'll customize the interface to match your expertise</p>
    </div>
    """, unsafe_allow_html=True)

    # Create three columns for experience cards
    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.markdown("""
        <div class="experience-card">
            <div class="card-header">
                <div class="card-icon">🌱</div>
                <h3 class="card-title">Beginner</h3>
                <p class="card-description">New to ODCS</p>
            </div>
            <div class="card-body">
                <ul class="feature-list">
                    <li class="feature-item">Step-by-step guidance</li>
                    <li class="feature-item">Detailed explanations</li>
                    <li class="feature-item">Simplified interface</li>
                    <li class="feature-item">Built-in tutorials</li>
                </ul>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Select Beginner", key="beginner_btn", use_container_width=True, type="primary"):
            logger.info("Beginner button clicked!")
            st.session_state.experience_level = ExperienceLevel.BEGINNER
            st.session_state.show_welcome = False
            logger.info("Experience level set to BEGINNER, triggering rerun...")
            st.rerun()

    with col2:
        st.markdown("""
        <div class="experience-card recommended">
            <div class="recommended-badge">
                <span class="badge-text">Recommended</span>
            </div>
            <div class="card-header">
                <div class="card-icon">🌿</div>
                <h3 class="card-title">Intermediate</h3>
                <p class="card-description">Some ODCS experience</p>
            </div>
            <div class="card-body">
                <ul class="feature-list">
                    <li class="feature-item">Contextual help</li>
                    <li class="feature-item">Balanced interface</li>
                    <li class="feature-item">Optional details</li>
                    <li class="feature-item">Smart suggestions</li>
                </ul>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Select Intermediate", key="intermediate_btn", use_container_width=True, type="primary"):
            logger.info("Intermediate button clicked!")
            st.session_state.experience_level = ExperienceLevel.INTERMEDIATE
            st.session_state.show_welcome = False
            logger.info("Experience level set to INTERMEDIATE, triggering rerun...")
            st.rerun()

    with col3:
        st.markdown("""
        <div class="experience-card">
            <div class="card-header">
                <div class="card-icon">🌳</div>
                <h3 class="card-title">Advanced</h3>
                <p class="card-description">ODCS expert</p>
            </div>
            <div class="card-body">
                <ul class="feature-list">
                    <li class="feature-item">Full control</li>
                    <li class="feature-item">All options visible</li>
                    <li class="feature-item">Minimal guidance</li>
                    <li class="feature-item">Power user tools</li>
                </ul>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Select Advanced", key="advanced_btn", use_container_width=True):
            logger.info("Advanced button clicked!")
            st.session_state.experience_level = ExperienceLevel.ADVANCED
            st.session_state.show_welcome = False
            logger.info("Experience level set to ADVANCED, triggering rerun...")
            st.rerun()

    # Return current experience level if set
    return st.session_state.get('experience_level', None)


def _render_experience_card(
    level: ExperienceLevel,
    icon: str,
    title: str,
    description: str,
    features: list,
    recommended: bool = False
) -> bool:
    """
    Render a premium experience level card with iOS-quality design.

    Args:
        level: Experience level enum
        icon: Card icon
        title: Card title
        description: Card description
        features: List of features
        recommended: Whether this is the recommended option

    Returns:
        True if card was clicked, False otherwise
    """
    # Create unique key for this card
    card_key = f"experience_card_{level.value}"

    # Recommended badge
    badge_html = """
    <div class="recommended-badge">
        <span class="badge-text">Recommended</span>
    </div>
    """ if recommended else ""

    # Build feature list
    features_html = "".join([
        f'<li class="feature-item">✓ {feature}</li>'
        for feature in features
    ])

    # Card HTML with premium styling
    card_html = f"""
    <div class="experience-card {'recommended' if recommended else ''}" id="{card_key}">
        {badge_html}
        <div class="card-header">
            <div class="card-icon">{icon}</div>
            <h3 class="card-title">{title}</h3>
            <p class="card-description">{description}</p>
        </div>
        <div class="card-body">
            <ul class="feature-list">
                {features_html}
            </ul>
        </div>
        <div class="card-footer">
            <div class="select-button">
                Select {title}
            </div>
        </div>
    </div>
    """

    st.markdown(card_html, unsafe_allow_html=True)

    # Use button for interaction with proper accessibility
    return st.button(
        f"Choose {title}",
        key=f"btn_{card_key}",
        help=f"Select {title} experience level: {description}",
        use_container_width=True,
        type="primary" if recommended else "secondary"
    )


def _apply_welcome_styles() -> None:
    """Apply world-class CSS styling following Apple's Human Interface Guidelines."""
    st.markdown("""
    <style>
    /* === DESIGN SYSTEM VARIABLES === */
    :root {
        /* Apple-inspired Color Palette with WCAG AA compliance */
        --primary-blue: #007AFF;      /* iOS Blue - 4.5:1 contrast on white */
        --primary-blue-dark: #0056CC; /* Darker blue for better contrast */
        --secondary-gray: #8E8E93;    /* iOS Secondary Gray */
        --background-primary: #FFFFFF;
        --background-secondary: #F2F2F7;
        --background-tertiary: #FFFFFF;
        --text-primary: #000000;      /* 21:1 contrast ratio */
        --text-secondary: #3C3C43;    /* 12.6:1 contrast ratio */
        --text-tertiary: #3C3C4399;   /* 4.5:1 contrast ratio */
        --success-green: #34C759;     /* iOS Green */
        --warning-orange: #FF9500;    /* iOS Orange */
        --error-red: #FF3B30;         /* iOS Red */
        --accent-purple: #AF52DE;     /* iOS Purple */

        /* Spacing System (8pt grid) */
        --spacing-xs: 4px;
        --spacing-sm: 8px;
        --spacing-md: 16px;
        --spacing-lg: 24px;
        --spacing-xl: 32px;
        --spacing-xxl: 48px;

        /* Typography Scale */
        --font-size-xs: 12px;
        --font-size-sm: 14px;
        --font-size-md: 16px;
        --font-size-lg: 18px;
        --font-size-xl: 24px;
        --font-size-xxl: 32px;
        --font-size-hero: 40px;

        /* Border Radius */
        --radius-sm: 6px;
        --radius-md: 12px;
        --radius-lg: 16px;
        --radius-xl: 20px;

        /* Shadows */
        --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.1);
        --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.15);
        --shadow-lg: 0 8px 24px rgba(0, 0, 0, 0.2);

        /* Animation */
        --transition-fast: 0.15s ease-out;
        --transition-normal: 0.25s ease-out;
        --transition-slow: 0.35s ease-out;
    }

    /* === RESET AND BASE STYLES === */
    .main .block-container {
        padding-top: var(--spacing-xl);
        padding-bottom: var(--spacing-xl);
        max-width: 1200px;
    }
    /* === HERO SECTION === */
    .welcome-hero {
        text-align: center;
        padding: var(--spacing-xxl) 0;
        margin-bottom: var(--spacing-xl);
    }

    .hero-icon {
        font-size: 64px;
        margin-bottom: var(--spacing-md);
        animation: float 3s ease-in-out infinite;
    }

    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }

    @keyframes fade-in {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes bounce {
        0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
        40% { transform: translateY(-10px); }
        60% { transform: translateY(-5px); }
    }

    .animate-fade-in {
        animation: fade-in 0.8s ease-out;
    }

    .animate-bounce {
        animation: bounce 2s infinite;
    }

    .loading-bar {
        width: 200px;
        height: 4px;
        background: #E5E5EA;
        border-radius: 2px;
        margin: var(--spacing-md) auto;
        overflow: hidden;
    }

    .loading-progress {
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, var(--primary-blue), var(--accent-purple));
        border-radius: 2px;
        animation: loading 2s ease-in-out;
    }

    @keyframes loading {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(0); }
    }

    .status-text {
        font-size: var(--font-size-sm);
        color: var(--success-green);
        margin-top: var(--spacing-sm);
        font-weight: 500;
    }

    .hero-title {
        font-size: var(--font-size-hero);
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 var(--spacing-sm) 0;
        letter-spacing: -0.02em;
    }

    .hero-subtitle {
        font-size: var(--font-size-lg);
        color: var(--text-secondary);
        margin: 0;
        font-weight: 400;
    }

    /* === VALUE PROPOSITION === */
    .value-proposition {
        background: linear-gradient(135deg, var(--background-secondary) 0%, #E5E5EA 100%);
        border-radius: var(--radius-lg);
        padding: var(--spacing-xl);
        margin-bottom: var(--spacing-xxl);
        border: 1px solid #E5E5EA;
    }

    .benefit-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: var(--spacing-lg);
    }

    .benefit-item {
        display: flex;
        align-items: flex-start;
        gap: var(--spacing-md);
    }

    .benefit-icon {
        font-size: 24px;
        flex-shrink: 0;
        margin-top: 2px;
    }

    .benefit-text {
        font-size: var(--font-size-md);
        line-height: 1.5;
    }

    .benefit-text strong {
        color: var(--text-primary);
        font-weight: 600;
    }
    /* === EXPERIENCE SECTION === */
    .experience-section {
        text-align: center;
        margin-bottom: var(--spacing-xl);
    }

    .section-title {
        font-size: var(--font-size-xl);
        font-weight: 600;
        color: var(--text-primary);
        margin: 0 0 var(--spacing-sm) 0;
    }

    .section-subtitle {
        font-size: var(--font-size-md);
        color: var(--text-secondary);
        margin: 0;
    }

    /* === EXPERIENCE CARDS === */
    .experience-card {
        background: var(--background-tertiary);
        border: 2px solid #E5E5EA;
        border-radius: var(--radius-lg);
        padding: var(--spacing-lg);
        margin-bottom: var(--spacing-md);
        cursor: pointer;
        transition: all var(--transition-normal);
        position: relative;
        overflow: hidden;
        box-shadow: var(--shadow-sm);
        height: 100%;
        display: flex;
        flex-direction: column;
    }

    .experience-card:hover {
        border-color: var(--primary-blue);
        box-shadow: var(--shadow-md);
        transform: translateY(-2px);
    }

    .experience-card.recommended {
        border-color: var(--primary-blue);
        background: linear-gradient(135deg, #F0F8FF 0%, #E6F3FF 100%);
    }

    .recommended-badge {
        position: absolute;
        top: -1px;
        right: -1px;
        background: var(--primary-blue);
        color: white;
        padding: var(--spacing-xs) var(--spacing-sm);
        border-radius: 0 var(--radius-lg) 0 var(--radius-sm);
        font-size: var(--font-size-xs);
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .card-header {
        text-align: center;
        margin-bottom: var(--spacing-md);
    }

    .card-icon {
        font-size: 32px;
        margin-bottom: var(--spacing-sm);
    }

    .card-title {
        font-size: var(--font-size-lg);
        font-weight: 600;
        color: var(--text-primary);
        margin: 0 0 var(--spacing-xs) 0;
    }

    .card-description {
        font-size: var(--font-size-sm);
        color: var(--text-secondary);
        margin: 0;
    }

    .card-body {
        flex-grow: 1;
        margin-bottom: var(--spacing-md);
    }

    .feature-list {
        list-style: none;
        padding: 0;
        margin: 0;
    }

    .feature-item {
        font-size: var(--font-size-sm);
        color: var(--text-secondary);
        margin-bottom: var(--spacing-xs);
        display: flex;
        align-items: center;
        gap: var(--spacing-xs);
    }

    .card-footer {
        margin-top: auto;
    }

    .select-button {
        background: var(--primary-blue);
        color: white;
        padding: var(--spacing-sm) var(--spacing-md);
        border-radius: var(--radius-sm);
        text-align: center;
        font-weight: 500;
        font-size: var(--font-size-sm);
        transition: all var(--transition-fast);
    }

    .experience-card:hover .select-button {
        background: var(--primary-blue-dark);
        transform: translateY(-1px);
    }
    /* === STREAMLIT BUTTON STYLING === */
    .stButton > button {
        width: 100% !important;
        padding: var(--spacing-md) var(--spacing-lg) !important;
        border-radius: var(--radius-md) !important;
        font-weight: 500 !important;
        font-size: var(--font-size-md) !important;
        transition: all var(--transition-normal) !important;
        margin-top: var(--spacing-sm) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: var(--shadow-md) !important;
    }

    .stButton > button:focus {
        outline: 2px solid var(--primary-blue) !important;
        outline-offset: 2px !important;
    }

    /* === EXPANDABLE SECTIONS === */
    .streamlit-expanderHeader {
        background: var(--background-secondary) !important;
        border-radius: var(--radius-sm) !important;
        border: 1px solid #E5E5EA !important;
        font-weight: 500 !important;
    }

    .streamlit-expanderContent {
        border: 1px solid #E5E5EA !important;
        border-top: none !important;
        border-radius: 0 0 var(--radius-sm) var(--radius-sm) !important;
        background: var(--background-tertiary) !important;
    }

    /* === FOOTER === */
    .welcome-footer {
        text-align: center;
        padding: var(--spacing-xl) 0;
        border-top: 1px solid #E5E5EA;
        margin-top: var(--spacing-xl);
    }

    .footer-text {
        font-size: var(--font-size-sm);
        color: var(--text-tertiary);
        margin: 0;
        font-style: italic;
    }

    /* === SPACING UTILITIES === */
    .spacer-large {
        height: var(--spacing-xl);
    }
    /* === RESPONSIVE DESIGN === */
    @media (max-width: 768px) {
        .hero-title {
            font-size: var(--font-size-xxl);
        }

        .benefit-grid {
            grid-template-columns: 1fr;
            gap: var(--spacing-md);
        }

        .experience-card {
            margin-bottom: var(--spacing-lg);
        }

        .main .block-container {
            padding-left: var(--spacing-md);
            padding-right: var(--spacing-md);
        }
    }

    /* === ACCESSIBILITY === */
    @media (prefers-reduced-motion: reduce) {
        * {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }

    /* High contrast mode support */
    @media (prefers-contrast: high) {
        .experience-card {
            border-width: 3px;
        }

        .select-button {
            border: 2px solid white;
        }
    }
    </style>
    """, unsafe_allow_html=True)