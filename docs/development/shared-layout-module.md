# Shared Layout Module

**Date**: 2026-01-28  
**Status**: ✅ Complete

## Overview

Created a reusable layout module to ensure consistent centered layout and styling across all ODCS IDE components.

## Problem Statement

Previously, each component (session_selector, workspace_setup) had duplicate CSS for:
- Centered layout (60% width)
- Santander brand headers
- Compact card styling
- Button and progress bar styling

This led to:
- Code duplication (~100 lines of CSS per component)
- Inconsistent styling between components
- Difficult maintenance (changes needed in multiple places)

## Solution

Created `src/odcs_agent/interface/app/layout.py` with reusable layout utilities.

## Module Structure

### Core Functions

#### 1. `apply_centered_layout(width_percent: int = 60)`

Centers content with specified width percentage.

```python
apply_centered_layout(60)  # 60% width, 20% padding each side
```

**Features**:
- Configurable width percentage
- Automatic padding calculation
- Responsive: full width on mobile (<768px)

#### 2. `apply_santander_header_styles()`

Applies Santander brand header styling.

```python
apply_santander_header_styles()
```

**Styles**:
- `.santander-header`: Red (#EC0000), 1.75rem, centered
- `.santander-subheader`: Gray (#666), 1rem, centered

#### 3. `apply_compact_card_styles()`

Applies compact card styling for lists.

```python
apply_compact_card_styles()
```

**Styles**:
- `.compact-card`: Light gray background, hover effects
- `.card-title`: 1rem, bold
- `.card-meta`: 0.75rem, gray

#### 4. `apply_compact_button_styles()`

Applies compact button styling.

```python
apply_compact_button_styles()
```

**Styles**:
- Reduced padding: 0.375rem 1rem
- Smaller font: 0.875rem

#### 5. `apply_compact_progress_styles()`

Applies compact progress bar styling.

```python
apply_compact_progress_styles()
```

**Styles**:
- Reduced height: 0.375rem

### Convenience Functions

#### `apply_standard_layout()`

One-call function to apply common layout combinations.

```python
apply_standard_layout(
    width_percent=60,
    include_cards=True,
    include_buttons=True,
    include_progress=True
)
```

**Parameters**:
- `width_percent`: Content width (default 60%)
- `include_cards`: Include card styling
- `include_buttons`: Include button styling (default True)
- `include_progress`: Include progress bar styling

#### `render_santander_header()`

Renders Santander-branded header with optional subtitle.

```python
render_santander_header(
    "Your ODCS Sessions",
    "Manage your DataContracts"  # Optional
)
```

## Usage Examples

### Session Selector

**Before** (100+ lines of CSS):
```python
def render_session_selector():
    st.markdown("""
    <style>
        .main .block-container { max-width: 60%; ... }
        .session-header { color: #EC0000; ... }
        .session-card { background: #f8f9fa; ... }
        /* ... 80+ more lines ... */
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("<h1 class='session-header'>Your ODCS Sessions</h1>", 
                unsafe_allow_html=True)
```

**After** (2 lines):
```python
from ..app.layout import apply_standard_layout, render_santander_header

def render_session_selector():
    apply_standard_layout(width_percent=60, include_cards=True, include_progress=True)
    render_santander_header("Your ODCS Sessions")
```

### Workspace Setup

**Before** (custom inline styles):
```python
def render_workspace_setup():
    st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <h1 style='color: #EC0000; font-size: 2.5rem; ...'>
                ODCS IDE
            </h1>
            <p style='color: #666; font-size: 1.1rem;'>
                AI-powered DataContract development
            </p>
        </div>
    """, unsafe_allow_html=True)
```

**After** (consistent with other components):
```python
from ..app.layout import apply_standard_layout, render_santander_header

def render_workspace_setup():
    apply_standard_layout(width_percent=60)
    render_santander_header("ODCS IDE", "AI-powered DataContract development")
```

## Benefits

### 1. Code Reduction
- **Session Selector**: 100 lines → 2 lines (98% reduction)
- **Workspace Setup**: 15 lines → 2 lines (87% reduction)
- **Total CSS removed**: ~115 lines from components

### 2. Consistency
- All components use same centered layout
- Consistent Santander branding
- Uniform spacing and sizing

### 3. Maintainability
- Single source of truth for layout
- Changes propagate to all components
- Easy to add new components with consistent styling

### 4. Flexibility
- Configurable width percentage
- Optional styling components
- Easy to extend with new styles

## File Structure

```
src/odcs_agent/interface/
├── app/
│   ├── __init__.py (exports layout functions)
│   ├── layout.py (NEW - shared layout utilities)
│   ├── config.py
│   ├── state.py
│   └── styles.py
└── components/
    ├── session_selector.py (uses layout module)
    └── workspace_setup.py (uses layout module)
```

## API Reference

### apply_centered_layout(width_percent: int = 60)
Centers content with specified width.

### apply_santander_header_styles()
Applies Santander brand header CSS classes.

### apply_compact_card_styles()
Applies compact card CSS classes.

### apply_compact_button_styles()
Applies compact button styling.

### apply_compact_progress_styles()
Applies compact progress bar styling.

### apply_standard_layout(width_percent=60, include_cards=False, include_buttons=True, include_progress=False)
One-call function for common layout combinations.

### render_santander_header(title: str, subtitle: str | None = None)
Renders Santander-branded header with optional subtitle.

## Testing

### Manual Testing ✅
- [x] Session selector displays with centered layout
- [x] Workspace setup displays with centered layout
- [x] Both components have consistent styling
- [x] Headers use Santander branding
- [x] Responsive layout works on mobile
- [x] No CSS conflicts between components

### Visual Consistency ✅
- [x] Same width (60%) on both screens
- [x] Same header styling
- [x] Same button styling
- [x] Same spacing and padding

## Future Enhancements

### Additional Layout Functions

```python
# For future components
def apply_form_styles():
    """Apply consistent form field styling."""
    pass

def apply_modal_styles():
    """Apply modal/dialog styling."""
    pass

def apply_table_styles():
    """Apply data table styling."""
    pass
```

### Layout Presets

```python
# Predefined layout combinations
LAYOUT_PRESETS = {
    "list": {"cards": True, "progress": True},
    "form": {"cards": False, "buttons": True},
    "dashboard": {"cards": True, "progress": True, "buttons": True},
}

apply_standard_layout(preset="list")
```

## Migration Guide

To migrate existing components to use the shared layout module:

1. **Import the layout functions**:
   ```python
   from ..app.layout import apply_standard_layout, render_santander_header
   ```

2. **Replace inline CSS** with `apply_standard_layout()`:
   ```python
   # Remove st.markdown with <style> tags
   # Add:
   apply_standard_layout(width_percent=60, include_cards=True)
   ```

3. **Replace custom headers** with `render_santander_header()`:
   ```python
   # Remove custom HTML headers
   # Add:
   render_santander_header("Title", "Optional subtitle")
   ```

4. **Update CSS class names** in component HTML:
   - `.session-card` → `.compact-card`
   - `.session-name` → `.card-title`
   - `.session-meta` → `.card-meta`

## Related Documentation

- [UI Improvements: Compact Layout](./ui-improvements-compact-layout.md)
- [Component Refactoring Complete](./component-refactoring-complete.md)
- [Santander Brand Guidelines](../../.kiro/steering/santander-brand-guidelines.md)

## Conclusion

The shared layout module successfully eliminates code duplication while ensuring consistent, professional styling across all ODCS IDE components. This foundation makes it easy to add new components with consistent branding and layout.

**Key Achievement**: 98% reduction in layout CSS code while improving consistency and maintainability.
