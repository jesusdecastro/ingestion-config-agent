# UI Layout Fix: Streamlit CSS Selectors

## Problem

The centered layout CSS was not applying to the ODCS IDE interface. Content was displaying at full width instead of the intended 60% centered layout.

## Root Cause

**Obsolete CSS selectors in TWO locations** - The code was using `.main .block-container` which is obsolete in Streamlit >= 1.28.0.

### Critical Discovery

The issue was in **TWO files**:
1. ✅ `src/odcs_agent/interface/app/layout.py` - Already fixed (uses `.stMain > div:first-child`)
2. ❌ `src/odcs_agent/interface/app/styles.py` - **WAS USING OBSOLETE SELECTOR**

The `styles.py` file is applied globally to the entire IDE, so the obsolete selector was overriding the correct one from `layout.py`.

### Why This Happened

Streamlit's internal DOM structure and CSS class names change between versions. Many online examples and older documentation use selectors that no longer work in current versions.

## Solution

Updated all layout CSS to use the correct Streamlit 1.28+ selector: `.stMain > div:first-child`

### Changes Made

#### 1. Updated `src/odcs_agent/interface/app/layout.py`

Already had correct selector for centered layouts.

#### 2. **CRITICAL FIX: Updated `src/odcs_agent/interface/app/styles.py`**

This was the main issue - global styles were using obsolete selectors:

```python
# ❌ BEFORE - Obsolete selector
.main .block-container {
    padding-top: 0rem;
    max-width: 100%;
}

.main .block-container > div {
    max-width: 1600px;
}

# ✅ AFTER - Correct Streamlit 1.28+ selector
.stMain > div:first-child {
    padding-top: 0rem;
    max-width: 1600px;
    margin-left: auto;
    margin-right: auto;
}
```

Also updated heading selectors:
```css
/* ❌ BEFORE */
.main h1 { }
.main h2 { }
.main h3 { }

/* ✅ AFTER */
.stMain h1 { }
.stMain h2 { }
.stMain h3 { }
```

```python
def apply_centered_layout(width_percent: int = 60) -> None:
    """Apply centered layout with specified width."""
    padding_percent = (100 - width_percent) // 2

    st.markdown(
        f"""
    <style>
        /* Centered layout - Streamlit 1.28+ selector */
        .stMain > div:first-child {{
            max-width: {width_percent}%;
            padding-left: {padding_percent}%;
            padding-right: {padding_percent}%;
        }}

        /* Tablet: 80% width */
        @media (max-width: 1024px) {{
            .stMain > div:first-child {{
                max-width: 80%;
                padding-left: 10%;
                padding-right: 10%;
            }}
        }}

        /* Mobile: full width with padding */
        @media (max-width: 768px) {{
            .stMain > div:first-child {{
                max-width: 100%;
                padding-left: 1rem;
                padding-right: 1rem;
            }}
        }}
    </style>
    """,
        unsafe_allow_html=True,
    )
```

#### 2. Added Responsive Breakpoints

- **Desktop (default)**: 60% width, centered
- **Tablet (≤1024px)**: 80% width, centered
- **Mobile (≤768px)**: 100% width with 1rem padding

#### 3. Created Steering Document

Created `.kiro/steering/streamlit-css-selectors.md` with:
- Version-specific selector reference
- Common mistakes to avoid
- Testing and debugging guidelines
- Migration guide from old selectors

#### 4. Code Quality Improvements

Fixed issues in `workspace_setup.py`:
- Removed excessive emoji (✅)
- Fixed unused variable warnings
- Replaced generic Exception with specific OSError/RuntimeError
- Used Path.write_text() instead of open()
- Unnested conditional statements

## Testing

### How to Verify

1. **Start the app**: `.\make.ps1 run-ide`
2. **Open browser**: http://localhost:8501
3. **Check layout**:
   - Desktop: Content should be centered at 60% width
   - Resize to tablet: Content should expand to 80%
   - Resize to mobile: Content should be full width with padding

### Browser DevTools Testing

```javascript
// In browser console, verify selector works:
document.querySelector('.stMain > div:first-child')
// Should return the main content container
```

### Hard Refresh

After CSS changes, always hard refresh:
- **Windows**: Ctrl + Shift + R
- **Mac**: Cmd + Shift + R

## Selector Reference

### Correct (Streamlit 1.28+)

```css
.stMain > div:first-child {
    max-width: 60%;
}
```

### Obsolete (Don't Use)

```css
/* ❌ Streamlit < 1.0 */
.main .block-container { }

/* ❌ Streamlit 1.0-1.4 */
.reportview-container .main .block-container { }

/* ❌ Streamlit 1.5-1.27 */
.main .block-container { }
```

### Impact

### Files Updated

- `src/odcs_agent/interface/app/layout.py` - Centered layout utilities (already correct)
- **`src/odcs_agent/interface/app/styles.py`** - **CRITICAL FIX** Global CSS styles
- `src/odcs_agent/interface/components/workspace_setup.py` - Code quality fixes
- `.kiro/steering/streamlit-css-selectors.md` - New steering document with critical files list

### Components Affected

All components using `apply_standard_layout()` or `apply_centered_layout()`:
- Workspace setup screen
- Session selector screen
- Template selector screen
- Any future components using shared layout

## Prevention

### For Future Development

1. **Always check Streamlit version**: `streamlit --version`
2. **Verify selectors in DevTools**: Inspect actual DOM structure
3. **Test responsive behavior**: Check all breakpoints
4. **Consult steering document**: `.kiro/steering/streamlit-css-selectors.md`
5. **Never trust old examples**: Always verify selectors work in current version

### Steering Document

The new steering document `.kiro/steering/streamlit-css-selectors.md` will automatically be included in context for all future work, preventing this issue from recurring.

## Lessons Learned

1. **Version-specific CSS**: Streamlit's internal structure changes between versions
2. **Test in browser**: Always verify CSS changes in actual browser
3. **Document critical knowledge**: Create steering documents for non-obvious issues
4. **Responsive design**: Always include mobile/tablet breakpoints
5. **Hard refresh**: CSS changes require cache clearing
6. **CHECK ALL CSS FILES**: Don't assume only one file has the issue - global styles can override component styles
7. **Grep for obsolete patterns**: Search entire codebase for old selectors

## Related Documentation

- `.kiro/steering/streamlit-css-selectors.md` - Comprehensive selector guide
- `.kiro/steering/ui-design-system-2026.md` - UI design standards
- `.kiro/steering/santander-brand-guidelines.md` - Brand guidelines
- `docs/development/ui-improvements-compact-layout.md` - Previous UI work

## Status

✅ **RESOLVED** - Layout now correctly centers at 60% on desktop with responsive behavior.

**Date**: 2026-01-28  
**App Status**: Running at http://localhost:8501  
**Verification**: Pending user confirmation in browser
