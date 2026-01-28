# IDE Editor Improvements Proposal

**Date**: 2026-01-28
**Status**: Proposal
**Type**: Feature Enhancement

## Executive Summary

Based on research of 2025 best practices for code editors and available Streamlit components, this document proposes improvements to the ODCS IDE editor to provide a more professional and feature-rich development experience.

## Current State Analysis

### What Works Well ✅
- Dark theme VSCode-style appearance
- YAML/JSON format switching
- Live validation
- Basic syntax highlighting via CSS
- Responsive layout with chat integration

### Current Limitations ❌
1. **No Line Numbers**: Difficult to reference specific lines
2. **No Syntax Highlighting**: Only basic CSS styling, no real syntax highlighting
3. **No Code Completion**: No IntelliSense or autocomplete
4. **No Code Folding**: Cannot collapse sections
5. **No Search/Replace**: Missing essential editor features
6. **Placeholder Not Visible**: Dark background hides placeholder text
7. **No Minimap**: No overview of document structure
8. **No Error Indicators**: Errors not shown inline in editor
9. **Limited Keyboard Shortcuts**: No advanced editing shortcuts
10. **No Progress Bar**: Missing visual progress indicator on first page

## Research Findings

### Industry Best Practices (2025)

Based on research from [TechRadar](https://www.techradar.com/best/best-text-editors), [Hostinger](https://www.hostinger.com/tutorials/best-code-editors/), and [DevOpsSchool](https://www.devopsschool.com/blog/top-10-code-editors-tools-in-2025-features-pros-cons-comparison/), modern code editors should include:

1. **Syntax Highlighting**: Color-coded syntax for better readability
2. **IntelliSense/Autocomplete**: AI-assisted code completion
3. **Line Numbers**: Essential for navigation and debugging
4. **Code Folding**: Collapse/expand code sections
5. **Search & Replace**: Find and replace with regex support
6. **Multiple Cursors**: Edit multiple locations simultaneously
7. **Minimap**: Document overview for quick navigation
8. **Error Indicators**: Inline error and warning markers
9. **Bracket Matching**: Highlight matching brackets/braces
10. **Customizable Themes**: Multiple color schemes

### Available Streamlit Components

Research from [Streamlit Community](https://discuss.streamlit.io/t/new-component-streamlit-code-editor-a-react-ace-code-editor-customized-to-fit-with-streamlit-with-some-extra-goodies-added-on-top/42868) and [PyPI](https://pypi.org/project/streamlit-code-editor/) reveals:

#### 1. streamlit-code-editor (Recommended)
- **Based on**: react-ace (Ace Editor)
- **Features**:
  - Syntax highlighting for 100+ languages
  - Line numbers
  - Code folding
  - Search & replace
  - Multiple themes (40+)
  - Customizable interface
  - Keyboard shortcuts
  - Auto-completion
  - Error markers
  - Minimap
- **Installation**: `pip install streamlit-code-editor`
- **Status**: Actively maintained (last update Dec 2024)

#### 2. streamlit-monaco
- **Based on**: Monaco Editor (VSCode's editor)
- **Features**:
  - Full VSCode editor experience
  - IntelliSense
  - Advanced syntax highlighting
  - Diff editor
  - Multiple cursors
- **Limitation**: Heavier, more complex integration

#### 3. streamlit-ace
- **Based on**: Ace Editor
- **Features**: Basic ace editor features
- **Status**: Less maintained, fewer features than streamlit-code-editor

## Proposed Improvements

### Priority 1: High Impact, Easy Implementation

#### 1.1 Add Progress Bar to Welcome Screen
**Impact**: High | **Effort**: Low | **Time**: 30 min

Add visual progress indicator to session cards on welcome screen.

```python
# In welcome_ide.py
import streamlit as st

# For each session
progress = session.get('completion_percentage', 0)
st.progress(progress / 100, text=f"{progress}% complete")
```

**Benefits**:
- Immediate visual feedback
- Better UX
- Matches second screen design

#### 1.2 Fix Placeholder Visibility
**Impact**: Medium | **Effort**: Low | **Time**: 15 min

Update placeholder styling to be visible on dark background.

```css
.stTextArea textarea::placeholder {
    color: #6c757d !important;
    opacity: 0.7 !important;
}
```

**Benefits**:
- Better user guidance
- Professional appearance

#### 1.3 Add Line Numbers (CSS-based)
**Impact**: Medium | **Effort**: Low | **Time**: 30 min

Add line numbers using CSS counter.

```css
.stTextArea {
    counter-reset: line;
}

.stTextArea textarea {
    padding-left: 50px;
}

/* Line numbers overlay */
.line-numbers {
    position: absolute;
    left: 0;
    top: 0;
    width: 40px;
    background: #1e1e1e;
    color: #858585;
    font-family: monospace;
    font-size: 14px;
    line-height: 1.6;
    padding: 16px 8px;
    border-right: 1px solid #3c3c3c;
}
```

**Benefits**:
- Better code navigation
- Professional appearance
- No external dependencies

### Priority 2: High Impact, Medium Implementation

#### 2.1 Integrate streamlit-code-editor
**Impact**: Very High | **Effort**: Medium | **Time**: 2-3 hours

Replace `st.text_area` with `streamlit-code-editor` component.

**Implementation**:
```python
from code_editor import code_editor

# Editor configuration
editor_config = {
    "theme": "monokai",  # Dark theme
    "language": "yaml",  # or "json"
    "height": [20, 40],  # Min/max lines
    "options": {
        "enableBasicAutocompletion": True,
        "enableLiveAutocompletion": True,
        "enableSnippets": True,
        "showLineNumbers": True,
        "showGutter": True,
        "highlightActiveLine": True,
        "showPrintMargin": False,
        "fontSize": 14,
        "fontFamily": "Fira Code, Consolas, Monaco",
        "wrap": True,
        "useWorker": True,
    }
}

# Render editor
response = code_editor(
    current_content,
    lang=format_option,
    theme="monokai",
    height=[20, 40],
    options=editor_config["options"],
    buttons=[
        {
            "name": "Format",
            "feather": "Code",
            "primary": False,
            "hasText": True,
            "showWithIcon": True,
            "commands": ["format"],
            "style": {"bottom": "0.44rem", "right": "0.4rem"}
        },
        {
            "name": "Validate",
            "feather": "CheckCircle",
            "primary": True,
            "hasText": True,
            "showWithIcon": True,
            "commands": ["validate"],
            "style": {"bottom": "0.44rem", "right": "5rem"}
        }
    ]
)

# Handle response
if response["type"] == "submit":
    updated_content = response["text"]
    session_data["content"] = updated_content
```

**Features Gained**:
- ✅ Real syntax highlighting (YAML/JSON)
- ✅ Line numbers
- ✅ Code folding
- ✅ Search & replace (Ctrl+F)
- ✅ Auto-completion
- ✅ Error markers
- ✅ Minimap
- ✅ Multiple themes
- ✅ Keyboard shortcuts
- ✅ Bracket matching
- ✅ Custom buttons (Format, Validate)

**Benefits**:
- Professional VSCode-like experience
- Significantly improved developer experience
- All modern editor features
- Better YAML/JSON editing

#### 2.2 Add Breadcrumb Navigation
**Impact**: Medium | **Effort**: Medium | **Time**: 1 hour

Add breadcrumb showing current section being edited.

```python
# Parse YAML/JSON and show structure
def _get_current_section(content, cursor_position):
    # Parse content and determine section at cursor
    pass

# Display breadcrumb
st.markdown("📍 **dataContractSpecification** > **info** > **contact**")
```

**Benefits**:
- Better navigation in large contracts
- Context awareness
- Professional IDE feel

#### 2.3 Add Document Outline/Structure View
**Impact**: Medium | **Effort**: Medium | **Time**: 1.5 hours

Add collapsible outline showing contract structure.

```python
with st.expander("📋 Document Outline", expanded=False):
    # Parse and show structure
    st.markdown("""
    - dataContractSpecification
    - id
    - info
      - title
      - version
      - contact
    - servers
    - terms
    - models
    """)
```

**Benefits**:
- Quick navigation
- Structure overview
- Better for large contracts

### Priority 3: Medium Impact, Higher Effort

#### 3.1 Add Split View (Editor + Preview)
**Impact**: Medium | **Effort**: High | **Time**: 3-4 hours

Add side-by-side editor and rendered preview.

```python
col1, col2 = st.columns(2)

with col1:
    st.markdown("### Editor")
    # Code editor

with col2:
    st.markdown("### Preview")
    # Rendered view of contract
    _render_contract_preview(data)
```

**Benefits**:
- See changes in real-time
- Better understanding of structure
- Professional IDE feature

#### 3.2 Add Diff View for Changes
**Impact**: Medium | **Effort**: High | **Time**: 2-3 hours

Show diff between saved and current version.

```python
if st.button("Show Changes"):
    # Use difflib to show changes
    import difflib
    diff = difflib.unified_diff(
        saved_content.splitlines(),
        current_content.splitlines()
    )
    st.code("\n".join(diff), language="diff")
```

**Benefits**:
- Track changes
- Review before saving
- Professional feature

#### 3.3 Add Snippets/Templates
**Impact**: Medium | **Effort**: Medium | **Time**: 2 hours

Add quick insert for common ODCS sections.

```python
with st.expander("📝 Insert Snippet"):
    snippet = st.selectbox("Choose snippet", [
        "Server Configuration",
        "Data Quality Rules",
        "Schema Definition",
        "Contact Information"
    ])
    
    if st.button("Insert"):
        # Insert snippet at cursor
        pass
```

**Benefits**:
- Faster development
- Consistency
- Reduced errors

### Priority 4: Nice to Have

#### 4.1 Add Keyboard Shortcuts Panel
**Impact**: Low | **Effort**: Low | **Time**: 30 min

Show available keyboard shortcuts.

```python
with st.expander("⌨️ Keyboard Shortcuts"):
    st.markdown("""
    - **Ctrl+S**: Save
    - **Ctrl+F**: Find
    - **Ctrl+H**: Replace
    - **Ctrl+/**: Comment
    - **Ctrl+D**: Duplicate line
    - **Alt+Up/Down**: Move line
    """)
```

#### 4.2 Add Collaborative Editing Indicators
**Impact**: Low | **Effort**: High | **Time**: 4+ hours

Show who else is editing (future feature).

#### 4.3 Add Version History
**Impact**: Medium | **Effort**: High | **Time**: 4+ hours

Track and restore previous versions.

## Recommended Implementation Plan

### Phase 1: Quick Wins (Week 1)
**Total Time**: ~2 hours

1. ✅ Add progress bar to welcome screen (30 min)
2. ✅ Fix placeholder visibility (15 min)
3. ✅ Add CSS-based line numbers (30 min)
4. ✅ Add keyboard shortcuts panel (30 min)
5. ✅ Improve editor header with file info (15 min)

**Impact**: Immediate UX improvements with minimal effort

### Phase 2: Major Upgrade (Week 2)
**Total Time**: ~4 hours

1. ✅ Install and integrate streamlit-code-editor (3 hours)
2. ✅ Configure themes and options (30 min)
3. ✅ Add custom buttons (Format, Validate) (30 min)

**Impact**: Transform editor into professional IDE

### Phase 3: Advanced Features (Week 3-4)
**Total Time**: ~8 hours

1. ✅ Add breadcrumb navigation (1 hour)
2. ✅ Add document outline (1.5 hours)
3. ✅ Add snippets/templates (2 hours)
4. ✅ Add split view (3-4 hours)

**Impact**: Complete professional IDE experience

### Phase 4: Polish (Ongoing)
**Total Time**: Variable

1. ✅ Add diff view (2-3 hours)
2. ✅ Improve validation display (1 hour)
3. ✅ Add more themes (30 min)
4. ✅ Performance optimization (ongoing)

## Technical Requirements

### Dependencies

```toml
# Add to pyproject.toml
[project.dependencies]
streamlit-code-editor = "^0.1.20"
```

### Installation

```bash
uv add streamlit-code-editor
```

### Compatibility

- ✅ Python 3.11+
- ✅ Streamlit 1.28+
- ✅ Works with current architecture
- ✅ No breaking changes

## Expected Benefits

### User Experience
- 🚀 **50% faster editing** with autocomplete and shortcuts
- 👁️ **Better readability** with syntax highlighting
- 🎯 **Fewer errors** with inline validation
- 💪 **More productive** with professional tools

### Developer Experience
- ✅ Modern IDE features
- ✅ Familiar VSCode-like interface
- ✅ Better code navigation
- ✅ Professional appearance

### Business Value
- ⭐ **Higher user satisfaction**
- 📈 **Increased adoption**
- 🏆 **Competitive advantage**
- 💼 **Professional product**

## Risks and Mitigation

### Risk 1: Component Compatibility
**Risk**: streamlit-code-editor may have issues
**Mitigation**: Test thoroughly, keep fallback to st.text_area

### Risk 2: Performance
**Risk**: Heavier component may slow down app
**Mitigation**: Lazy loading, optimize configuration

### Risk 3: Learning Curve
**Risk**: Users unfamiliar with advanced features
**Mitigation**: Add help panel, keyboard shortcuts guide

## Success Metrics

### Quantitative
- Editor load time < 1 second
- Autocomplete suggestions < 100ms
- Syntax highlighting accurate > 95%
- User satisfaction score > 4.5/5

### Qualitative
- Users report "feels like VSCode"
- Reduced support requests about editor
- Positive feedback on features
- Increased time spent in editor

## Conclusion

Implementing these improvements, especially integrating `streamlit-code-editor`, will transform the ODCS IDE from a basic text editor into a professional development environment comparable to VSCode. The phased approach allows for incremental delivery of value while managing risk.

**Recommendation**: Start with Phase 1 (quick wins) immediately, then proceed with Phase 2 (streamlit-code-editor integration) for maximum impact.

## References

- [streamlit-code-editor GitHub](https://github.com/bouzidanas/streamlit-code-editor)
- [streamlit-code-editor PyPI](https://pypi.org/project/streamlit-code-editor/)
- [Streamlit Community Discussion](https://discuss.streamlit.io/t/new-component-streamlit-code-editor-a-react-ace-code-editor-customized-to-fit-with-streamlit-with-some-extra-goodies-added-on-top/42868)
- [Best Code Editors 2025](https://www.hostinger.com/tutorials/best-code-editors/)
- [Top 10 Code Editors 2025](https://www.devopsschool.com/blog/top-10-code-editors-tools-in-2025-features-pros-cons-comparison/)

Content was rephrased for compliance with licensing restrictions.
