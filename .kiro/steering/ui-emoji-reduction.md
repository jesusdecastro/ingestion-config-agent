---
inclusion: fileMatch
fileMatchPattern: 'src/odcs_agent/interface/**/*.py'
---

# UI Emoji Reduction Guidelines

## Problem Statement

Excessive emoji use creates visual noise, reduces professionalism, and can distract from core functionality. Professional interfaces use emojis strategically, not decoratively.

## Emoji Audit Checklist

### Current State Analysis

Before making changes, audit emoji usage:

```python
# Count emojis per component
# Target: Max 2-3 emojis per screen/component
# Current: Often 10+ emojis per screen
```

### Reduction Strategy

1. **Remove decorative emojis** - Emojis that don't convey status or meaning
2. **Keep functional emojis** - Status indicators (✅❌⚠️) and critical icons
3. **Replace with text** - Use clear labels instead of emoji descriptions

## Specific Reduction Rules

### Title and Headers

```python
# ❌ BEFORE
st.title("🚀 ODCS Agent 🎉")
st.subheader("💬 Chat with AI Assistant 🤖")

# ✅ AFTER
st.title("ODCS Agent")
st.subheader("Chat Assistant")
```

### Welcome Messages

```python
# ❌ BEFORE
st.info("👋 Welcome! 🌟 Let's create something amazing! 💪✨")

# ✅ AFTER
st.info("Welcome to ODCS Agent. Create and validate DataContracts with AI assistance.")
```

### Button Labels

```python
# ❌ BEFORE
st.button("🚀 Let's Go! 💪")
st.button("🎯 Start Now! ✨")

# ✅ AFTER
st.button("Get Started", type="primary")
st.button("Continue")
```

### Status Messages

```python
# ✅ KEEP - Functional status indicators
st.success("✅ Validation passed")
st.error("❌ Validation failed")
st.warning("⚠️ Review required")

# ❌ REMOVE - Decorative additions
st.success("🎉 Awesome! 🌟 You're on fire! 🔥")
```

### Navigation

```python
# ❌ BEFORE
st.sidebar.title("📋 Navigation 🧭")
st.sidebar.button("🏠 Home")
st.sidebar.button("⚙️ Settings")

# ✅ AFTER
st.sidebar.title("Navigation")
st.sidebar.button("Home")
st.sidebar.button("Settings")
```

### Progress Indicators

```python
# ❌ BEFORE
st.info("🎯 Progress: 50% 🚀 Keep going! 💪")

# ✅ AFTER
st.progress(0.5, text="50% complete")
```

## Allowed Emoji Usage

### Status Indicators (Keep These)

- ✅ Success/Complete
- ❌ Error/Failed
- ⚠️ Warning/Caution
- ℹ️ Information

### Section Icons (One Per Major Section)

- 📋 Forms/Documents
- 💬 Chat/Communication
- 🛠️ Tools/IDE
- 📊 Analytics/Reports

### Experience Levels (Minimal)

- 🌱 Beginner
- 🌿 Intermediate  
- 🌳 Advanced

## Implementation Priority

### High Priority (Remove Immediately)

1. Multiple emojis in single text string
2. Decorative emojis in titles/headers
3. Emoji-heavy button labels
4. Excessive celebration emojis

### Medium Priority

1. Redundant emojis in navigation
2. Emoji-heavy help text
3. Decorative section dividers

### Low Priority (Keep If Functional)

1. Single status indicator emojis
2. Experience level icons
3. Major section icons (max 1 per section)

## Testing Checklist

After emoji reduction:

- [ ] No more than 2-3 emojis visible per screen
- [ ] All remaining emojis serve a functional purpose
- [ ] Text is clear without emoji context
- [ ] Professional appearance maintained
- [ ] Accessibility not impacted (emojis have text alternatives)

## Quick Reference

**Remove**: 🚀🎉💪✨🌟🔥🎯💡⚡👋🤷😅🏆🎊🎈
**Keep**: ✅❌⚠️ℹ️📋💬🛠️📊

**Principle**: If removing the emoji doesn't change the meaning, remove it.
