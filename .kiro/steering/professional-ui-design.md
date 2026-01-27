---
inclusion: fileMatch
fileMatchPattern: 'src/odcs_agent/interface/**/*.py'
---

# Professional UI Design Standards

## Core Principle: Less is More

Professional interfaces prioritize clarity, functionality, and user confidence over decoration. Every visual element must serve a purpose.

## Emoji Usage Guidelines

### ❌ Avoid Excessive Emojis

**Problem**: Too many emojis create visual noise and reduce professionalism.

```python
# ❌ BAD - Emoji overload
st.title("🚀 ODCS Agent 🎉 - Create DataContracts! 💪✨")
st.info("👋 Welcome! 🌟 Let's get started! 🎯")
```

```python
# ✅ GOOD - Strategic emoji use
st.title("ODCS Agent")
st.caption("AI-powered DataContract creation")
```

### ✅ Strategic Emoji Placement

Use emojis sparingly for:
- **Status indicators**: ✅ Success, ❌ Error, ⚠️ Warning
- **Section icons**: One per major section (📋 Form, 💬 Chat, 🛠️ IDE)
- **Action feedback**: Confirmation messages only

**Maximum**: 1-2 emojis per screen section.

## Typography Hierarchy

### Clear Visual Structure

```python
# ✅ Professional hierarchy
st.title("Section Name")           # H1 - Page title only
st.subheader("Subsection")         # H2 - Major sections
st.markdown("**Field Label**")     # Bold - Form labels
st.caption("Helper text")          # Small - Supplementary info
```

### Avoid Markdown Abuse

```python
# ❌ BAD - Excessive formatting
st.markdown("### 🎉 **Welcome!!!** 🚀")
st.markdown("*Let's* **get** ***started!!!***")

# ✅ GOOD - Clean and clear
st.subheader("Welcome")
st.write("Let's get started")
```

## Color and Contrast

### Professional Color Palette

```python
# Use Streamlit's semantic colors
st.success("Operation completed")    # Green - Success
st.error("Validation failed")        # Red - Errors
st.warning("Review required")        # Yellow - Warnings
st.info("Additional information")    # Blue - Info

# Avoid custom colors unless necessary
```

### WCAG AA Compliance

- **Text contrast**: Minimum 4.5:1 ratio
- **Large text**: Minimum 3:1 ratio
- **Interactive elements**: Clear focus indicators

## Spacing and Layout

### Consistent Spacing

```python
# ✅ Use Streamlit's built-in spacing
st.divider()                    # Section separators
st.markdown("---")              # Alternative divider

# Use columns for layout
col1, col2 = st.columns(2)
with col1:
    st.metric("Completed", "5/10")
with col2:
    st.metric("Progress", "50%")
```

### Avoid Visual Clutter

```python
# ❌ BAD - Too much happening
st.balloons()
st.snow()
st.success("🎉 Great! 🌟")
st.info("💡 Tip! ✨")

# ✅ GOOD - Clean feedback
st.success("Section completed")
```

## Button Design

### Clear Action Labels

```python
# ❌ BAD - Unclear or cute
if st.button("🚀 Let's Go! 💪"):
    pass

# ✅ GOOD - Clear and professional
if st.button("Continue", type="primary"):
    pass

if st.button("Save Draft"):
    pass
```

### Button Hierarchy

```python
# Primary action - one per screen
st.button("Submit", type="primary")

# Secondary actions
st.button("Save Draft", type="secondary")

# Tertiary actions
st.button("Cancel")
```

## Form Design

### Professional Form Layout

```python
# ✅ Clean form structure
with st.form("contract_metadata"):
    st.subheader("Contract Information")
    
    contract_id = st.text_input(
        "Contract ID",
        help="Unique identifier for this contract"
    )
    
    version = st.text_input(
        "Version",
        value="1.0.0",
        help="Semantic version (e.g., 1.0.0)"
    )
    
    submitted = st.form_submit_button("Save", type="primary")
```

### Field Validation

```python
# ✅ Clear validation feedback
if not contract_id:
    st.error("Contract ID is required")
elif not is_valid_id(contract_id):
    st.error("Contract ID must be alphanumeric")
else:
    st.success("Valid contract ID")
```

## Progress Indicators

### Subtle Progress Display

```python
# ✅ Professional progress tracking
st.progress(0.6, text="60% complete")

# Or use metrics
col1, col2, col3 = st.columns(3)
col1.metric("Completed", "6")
col2.metric("Remaining", "4")
col3.metric("Progress", "60%")
```

## Loading States

### Professional Loading Indicators

```python
# ✅ Clear loading state
with st.spinner("Validating contract..."):
    result = validate_contract(data)

# Avoid excessive loading messages
# ❌ BAD
with st.spinner("🚀 Validating! ⚡ Please wait! 🎯"):
    pass
```

## Error Messages

### Actionable Error Feedback

```python
# ✅ GOOD - Clear and actionable
st.error("Validation failed: Contract ID is required")
st.info("Provide a unique identifier for your contract")

# ❌ BAD - Vague or cute
st.error("Oops! 😅 Something went wrong! 🤷")
```

## Navigation

### Clear Navigation Structure

```python
# ✅ Professional navigation
tab1, tab2, tab3 = st.tabs(["Form Builder", "Code Editor", "Chat Assistant"])

with tab1:
    render_form_interface()

with tab2:
    render_code_editor()

with tab3:
    render_chat_interface()
```

## Accessibility

### Keyboard Navigation

- All interactive elements must be keyboard accessible
- Logical tab order
- Clear focus indicators

### Screen Reader Support

```python
# ✅ Descriptive labels
st.button("Submit contract", help="Submit the contract for validation")

# ❌ BAD - Non-descriptive
st.button("Go")
```

## Mobile Responsiveness

### Touch-Friendly Design

```python
# Ensure buttons are large enough for touch
st.button("Submit", use_container_width=True)  # Full width on mobile

# Use responsive columns
col1, col2 = st.columns([2, 1])  # Ratio-based layout
```

## Professional Tone

### Writing Style

- **Clear**: Use simple, direct language
- **Concise**: Avoid unnecessary words
- **Professional**: No slang or excessive enthusiasm
- **Helpful**: Provide context when needed

```python
# ❌ BAD
st.info("Woohoo! 🎉 You're doing amazing! Keep it up, superstar! ⭐✨")

# ✅ GOOD
st.info("Section completed. Continue to the next section.")
```

## Implementation Checklist

- [ ] Remove excessive emojis (max 1-2 per section)
- [ ] Establish clear typography hierarchy
- [ ] Use semantic colors consistently
- [ ] Implement proper spacing and layout
- [ ] Create clear button hierarchy
- [ ] Design professional forms with validation
- [ ] Add subtle progress indicators
- [ ] Write actionable error messages
- [ ] Ensure keyboard accessibility
- [ ] Test mobile responsiveness
- [ ] Use professional, helpful tone

## Examples from ODCS Agent

### Before (Too Many Emojis)

```python
st.title("🚀 ODCS Agent 🎉")
st.info("👋 Welcome! 🌟 Let's create something amazing! 💪✨")
if st.button("🎯 Let's Go! 🚀"):
    st.balloons()
    st.success("🎉 Awesome! 🌟 You're on fire! 🔥")
```

### After (Professional)

```python
st.title("ODCS Agent")
st.caption("AI-powered DataContract creation")
st.write("Create and validate ODCS DataContracts with intelligent assistance.")

if st.button("Get Started", type="primary"):
    st.success("Welcome! Select your experience level to begin.")
```

## Key Takeaway

Professional UI design is about **clarity, consistency, and user confidence**. Every element should serve a purpose. When in doubt, simplify.
