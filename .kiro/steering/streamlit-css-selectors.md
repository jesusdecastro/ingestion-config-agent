# Streamlit CSS Selectors - Critical Knowledge

## Problem Statement

Streamlit's internal CSS class names and DOM structure **change between versions**. Using outdated selectors will result in CSS that doesn't work, causing layout issues that are difficult to debug.

## Critical Rule

**ALWAYS use version-specific CSS selectors for Streamlit >= 1.28.0**

## Correct Selectors (Streamlit 1.28+)

### Main Content Container

```css
/* ✅ CORRECT - Works in Streamlit 1.28+ */
.stMain > div:first-child {
    max-width: 60%;
    padding-left: 20%;
    padding-right: 20%;
}
```

### Common Mistakes

```css
/* ❌ WRONG - Obsolete (Streamlit < 1.0) */
.main .block-container {
    max-width: 60%;
}

/* ❌ WRONG - Obsolete (Streamlit < 1.5) */
.reportview-container .main .block-container {
    max-width: 60%;
}

/* ❌ WRONG - Doesn't work */
section.main > div {
    max-width: 60%;
}
```

## Version History

| Streamlit Version | Correct Selector | Status |
|-------------------|------------------|--------|
| < 1.0 | `.main .block-container` | Obsolete |
| 1.0 - 1.4 | `.reportview-container .main .block-container` | Obsolete |
| 1.5 - 1.27 | `.main .block-container` | Obsolete |
| **1.28+** | **`.stMain > div:first-child`** | **Current** |
| 1.40+ | `.stMain > div:first-child` | Current |

## Common Use Cases

### 1. Centered Layout with Custom Width

```python
def apply_centered_layout(width_percent: int = 60) -> None:
    """Apply centered layout with specified width."""
    padding_percent = (100 - width_percent) // 2
    
    st.markdown(
        f"""
    <style>
        .stMain > div:first-child {{
            max-width: {width_percent}%;
            padding-left: {padding_percent}%;
            padding-right: {padding_percent}%;
        }}
    </style>
    """,
        unsafe_allow_html=True,
    )
```

### 2. Responsive Layout

```python
st.markdown(
    """
<style>
    /* Desktop: 60% width */
    .stMain > div:first-child {
        max-width: 60%;
        padding-left: 20%;
        padding-right: 20%;
    }
    
    /* Tablet: 80% width */
    @media (max-width: 1024px) {
        .stMain > div:first-child {
            max-width: 80%;
            padding-left: 10%;
            padding-right: 10%;
        }
    }
    
    /* Mobile: 100% width */
    @media (max-width: 768px) {
        .stMain > div:first-child {
            max-width: 100%;
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)
```

### 3. Full Width Layout

```python
st.markdown(
    """
<style>
    .stMain > div:first-child {
        max-width: 100%;
        padding-left: 1rem;
        padding-right: 1rem;
    }
</style>
""",
    unsafe_allow_html=True,
)
```

## Other Useful Selectors (Streamlit 1.28+)

### Header

```css
/* Streamlit header/toolbar */
.stApp [data-testid="stHeader"] {
    background-color: #EC0000;
}
```

### Sidebar

```css
/* Sidebar container */
section[data-testid="stSidebar"] {
    width: 300px;
}
```

### Buttons

```css
/* All buttons */
.stButton > button {
    padding: 0.5rem 1rem;
}

/* Primary buttons */
.stButton > button[kind="primary"] {
    background-color: #EC0000;
}
```

### Text Inputs

```css
/* Text input fields */
.stTextInput > div > div > input {
    border: 2px solid #ccc;
}
```

### Containers

```css
/* Containers with keys */
.st-key-my_container {
    background-color: #f0f0f0;
}
```

## Testing CSS Selectors

### Method 1: Browser DevTools

1. Open browser DevTools (F12)
2. Inspect the element you want to style
3. Look for the actual class names in the DOM
4. Test your selector in the Console:
   ```javascript
   document.querySelector('.stMain > div:first-child')
   ```

### Method 2: Test in Streamlit

```python
import streamlit as st

# Test selector
st.markdown(
    """
<style>
    .stMain > div:first-child {
        border: 5px solid red !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

st.write("If you see a red border around the content, the selector works!")
```

## Debugging Tips

### 1. Selector Not Working?

- Check Streamlit version: `streamlit --version`
- Inspect actual DOM structure in browser DevTools
- Try adding `!important` to CSS rules
- Verify selector specificity

### 2. CSS Not Applying?

```python
# Force CSS reload by adding timestamp
import time

st.markdown(
    f"""
<style>
    /* {time.time()} */
    .stMain > div:first-child {{
        max-width: 60%;
    }}
</style>
""",
    unsafe_allow_html=True,
)
```

### 3. Check for Conflicts

```python
# Use very specific selectors
st.markdown(
    """
<style>
    .stApp .stMain > div:first-child {
        max-width: 60% !important;
    }
</style>
""",
    unsafe_allow_html=True,
)
```

## Best Practices

### 1. Always Use Version-Specific Selectors

```python
# ✅ GOOD - Document the version
"""
CSS selectors for Streamlit 1.28+
"""

# ❌ BAD - No version documentation
"""
CSS selectors
"""
```

### 2. Test on Multiple Browsers

- Chrome/Edge (Chromium)
- Firefox
- Safari

### 3. Use Responsive Design

Always include mobile breakpoints:

```css
@media (max-width: 768px) {
    .stMain > div:first-child {
        max-width: 100%;
        padding-left: 1rem;
        padding-right: 1rem;
    }
}
```

### 4. Avoid Overly Specific Selectors

```css
/* ❌ BAD - Too specific, fragile */
.stApp > div > div > section.stMain > div:first-child > div > div {
    max-width: 60%;
}

/* ✅ GOOD - Specific enough, not fragile */
.stMain > div:first-child {
    max-width: 60%;
}
```

## Common Pitfalls

### 1. Using Old Documentation

Many Streamlit CSS examples online use obsolete selectors. Always verify with current version.

### 2. Not Testing Responsive Behavior

Desktop-only CSS will break on mobile. Always test:
- Desktop (1920px)
- Tablet (768px)
- Mobile (375px)

### 3. Forgetting `!important`

Sometimes Streamlit's default styles have high specificity:

```css
.stMain > div:first-child {
    max-width: 60% !important;  /* Force override */
}
```

### 4. Not Handling Streamlit Reruns

CSS is re-injected on every rerun. Keep it lightweight.

## Resources

### Official Documentation

- [Streamlit Docs](https://docs.streamlit.io/)
- [Streamlit Forum](https://discuss.streamlit.io/)

### Useful Forum Threads

- [CSS for Controlling App Width No Longer Works in Streamlit 1.40](https://discuss.streamlit.io/t/css-for-controlling-app-width-no-longer-works-in-streamlit-1-40/86205)
- [Where to set page width when set into non widescreen mode?](https://discuss.streamlit.io/t/where-to-set-page-width-when-set-into-non-widescreeen-mode/959)

### Testing Tools

- Browser DevTools (F12)
- [CSS Specificity Calculator](https://specificity.keegan.st/)
- Streamlit's built-in inspector (Ctrl+Shift+I in dev mode)

## Migration Guide

### From Old Selectors to New

```python
# OLD (Streamlit < 1.28)
st.markdown("""
<style>
    .main .block-container {
        max-width: 1200px;
    }
</style>
""", unsafe_allow_html=True)

# NEW (Streamlit >= 1.28)
st.markdown("""
<style>
    .stMain > div:first-child {
        max-width: 1200px;
    }
</style>
""", unsafe_allow_html=True)
```

## Conclusion

**Always use `.stMain > div:first-child` for main content styling in Streamlit 1.28+**

When in doubt:
1. Check Streamlit version
2. Inspect DOM in browser DevTools
3. Test selector in Console
4. Verify on multiple screen sizes

**Never trust old examples without verifying the selector works in your Streamlit version.**

## Critical Files to Check

When working with Streamlit layouts, always verify these files use correct selectors:

### Layout Files
- `src/odcs_agent/interface/app/layout.py` - Shared layout utilities
- `src/odcs_agent/interface/app/styles.py` - **CRITICAL** Global CSS styles

### Component Files
- `src/odcs_agent/interface/components/workspace_setup.py`
- `src/odcs_agent/interface/components/session_selector.py`
- `src/odcs_agent/interface/components/template_selector.py`
- `src/odcs_agent/interface/components/ide.py` - Main IDE component

### Common Mistakes in These Files

1. **Using `.main .block-container`** instead of `.stMain > div:first-child`
2. **Using `.main h1`** instead of `.stMain h1` for heading styles
3. **Not including responsive breakpoints** for mobile/tablet
4. **Forgetting to test** on actual browser after changes

### Quick Audit Checklist

```bash
# Search for obsolete selectors
grep -r "\.main \.block-container" src/
grep -r "\.main h[1-3]" src/

# Should return no results if all selectors are updated
```
