# ODCS IDE Refactoring Plan

## Current Issues

### 1. **Navigation Flow Problem**
- ❌ After selecting session, goes back to welcome/selector
- ❌ No clear session selector screen
- ❌ Confusing state transitions

### 2. **Missing Components**
- ❌ No dedicated session selector screen
- ❌ No progress tracking visible
- ❌ No 70/30 split view in IDE
- ❌ AI suggestions not integrated with editor

### 3. **State Management**
- ❌ `current_view` not properly managed
- ❌ Session transitions unclear
- ❌ No clear separation between states

---

## Required Changes

### 1. Add New View: `session_selector`

**New File:** `src/odcs_agent/interface/components/session_selector.py`

**Purpose:** Show list of sessions with progress, allow selection

**Features:**
- List all sessions from workspace
- Show completion percentage
- Show last modified date
- Search/filter sessions
- "New Session" button
- Click session → Load IDE

---

### 2. Fix Navigation Flow

**Current Flow (BROKEN):**
```
Welcome → (select workspace) → Welcome again → ???
```

**New Flow (CORRECT):**
```
Welcome (no workspace)
    ↓ [Open workspace]
Session Selector (workspace set, no active session)
    ↓ [Select session] or [New session → Template selector]
IDE View (session active)
    ↓ [Close session]
Session Selector (back to list)
```

---

### 3. State Machine

**States:**
1. `welcome` - No workspace configured
2. `session_selector` - Workspace set, choosing session
3. `template_selector` - Creating new session
4. `ide` - Active session, editing

**Transitions:**
```python
welcome → session_selector: workspace configured
session_selector → template_selector: click "New Session"
session_selector → ide: click existing session
template_selector → ide: template selected & session created
ide → session_selector: click "Close Session"
```

---

### 4. Session Selector Component

```python
# src/odcs_agent/interface/components/session_selector.py

def render_session_selector() -> Optional[Dict[str, Any]]:
    """
    Render session selector screen.
    
    Shows list of available sessions with:
    - Session name
    - Completion percentage
    - Last modified
    - Progress bar
    
    Returns action dict or None
    """
    st.markdown("## Your ODCS Sessions")
    
    # Search bar
    search = st.text_input("🔍 Search sessions", placeholder="Filter by name...")
    
    # New session button
    if st.button("➕ New Session", type="primary"):
        return {"action": "new_session"}
    
    # Load sessions
    sessions = _load_all_sessions()
    
    # Filter by search
    if search:
        sessions = [s for s in sessions if search.lower() in s['name'].lower()]
    
    # Display sessions
    for session in sessions:
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"### {session['name']}")
                st.caption(f"Last modified: {session['last_modified']}")
            
            with col2:
                # Progress
                progress = session.get('completion_percentage', 0)
                st.metric("Progress", f"{progress}%")
                st.progress(progress / 100)
            
            with col3:
                if st.button("Open", key=f"open_{session['id']}"):
                    return {
                        "action": "open_session",
                        "session": session
                    }
            
            st.divider()
    
    return None
```

---

### 5. Update Main App Flow

```python
# src/odcs_agent/interface/streamlit_app_ide.py

def run(self) -> None:
    """Run the main IDE application."""
    self._apply_custom_css()
    
    # Determine current state
    has_workspace = st.session_state.get("storage_configured", False)
    has_active_session = st.session_state.get("current_session") is not None
    show_template_modal = st.session_state.get("show_template_modal", False)
    
    # State machine
    if not has_workspace:
        # State: welcome
        action = render_welcome_ide()
        if action and action.get("action") == "workspace_configured":
            st.session_state.storage_configured = True
            st.rerun()
    
    elif show_template_modal:
        # State: template_selector
        result = render_template_selector()
        if result:
            # Create session and open IDE
            session = _create_session_from_template(result)
            st.session_state.current_session = session
            st.session_state.show_template_modal = False
            st.rerun()
    
    elif not has_active_session:
        # State: session_selector
        action = render_session_selector()
        if action:
            if action["action"] == "new_session":
                st.session_state.show_template_modal = True
                st.rerun()
            elif action["action"] == "open_session":
                st.session_state.current_session = action["session"]
                st.rerun()
    
    else:
        # State: ide (active session)
        action = render_ide_editor()
        if action and action.get("action") == "close_session":
            st.session_state.current_session = None
            st.rerun()
```

---

### 6. IDE Editor with 70/30 Split

```python
# src/odcs_agent/interface/components/ide_editor.py

def render_ide_editor() -> Optional[Dict[str, Any]]:
    """Render main IDE with split view."""
    
    session = st.session_state.current_session
    
    # Top bar
    _render_top_bar(session)
    
    # Split view: 70% editor, 30% chat
    col_editor, col_chat = st.columns([7, 3])
    
    with col_editor:
        _render_editor_panel(session)
    
    with col_chat:
        _render_chat_panel(session)
    
    return None


def _render_top_bar(session: Dict) -> None:
    """Render top bar with session info and actions."""
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"### {session['name']}")
        progress = session.get('completion_percentage', 0)
        st.progress(progress / 100, text=f"{progress}% complete")
    
    with col2:
        if st.button("💾 Save"):
            _save_session(session)
        if st.button("📤 Export"):
            _export_session(session)
    
    with col3:
        if st.button("✓ Validate"):
            _validate_session(session)
        if st.button("✕ Close"):
            return {"action": "close_session"}


def _render_editor_panel(session: Dict) -> None:
    """Render code editor panel."""
    st.markdown("#### Editor")
    
    # For now, use text_area (later: Monaco editor)
    content = st.text_area(
        "ODCS Contract",
        value=session.get('content', ''),
        height=600,
        key="editor_content"
    )
    
    # Update session content
    if content != session.get('content'):
        session['content'] = content
        st.session_state.unsaved_changes = True


def _render_chat_panel(session: Dict) -> None:
    """Render AI chat panel."""
    st.markdown("#### AI Assistant")
    
    # Chat history
    chat_history = st.session_state.get('chat_history', [])
    
    for msg in chat_history:
        if msg['role'] == 'user':
            st.markdown(f"**You:** {msg['content']}")
        else:
            st.markdown(f"**AI:** {msg['content']}")
            if 'suggestion' in msg:
                if st.button("Apply", key=f"apply_{msg['id']}"):
                    _apply_suggestion(msg['suggestion'])
    
    # Input
    user_input = st.text_input("Ask AI...", key="chat_input")
    if st.button("Send"):
        _send_to_ai(user_input)
```

---

### 7. Progress Calculation

```python
def calculate_completion(content: str) -> int:
    """
    Calculate completion percentage of ODCS contract.
    
    :param content: YAML/JSON content
    :returns: Percentage 0-100
    """
    try:
        import yaml
        data = yaml.safe_load(content)
        
        # Required fields
        required = [
            'dataContractSpecification',
            'id',
            'info',
            'servers',
            'terms',
            'models',
            'quality'
        ]
        
        filled_required = sum(1 for field in required if field in data and data[field])
        required_score = (filled_required / len(required)) * 60
        
        # Optional fields
        optional = ['tags', 'links', 'examples']
        filled_optional = sum(1 for field in optional if field in data and data[field])
        optional_score = (filled_optional / len(optional)) * 20
        
        # Validation
        validation_score = 20 if _validate_contract(data) else 0
        
        return int(required_score + optional_score + validation_score)
        
    except Exception:
        return 0
```

---

## Implementation Steps

### Step 1: Create Session Selector (1-2 hours)
1. Create `session_selector.py`
2. Implement session list rendering
3. Add search/filter
4. Add progress display

### Step 2: Fix Navigation Flow (1 hour)
1. Update `streamlit_app_ide.py` with state machine
2. Remove `current_view` variable
3. Use boolean flags instead
4. Test all transitions

### Step 3: Update Welcome Screen (30 min)
1. Remove session list from welcome
2. Only show workspace selector
3. After workspace set → go to session selector

### Step 4: Implement 70/30 Split (1 hour)
1. Update `ide_editor.py`
2. Add split columns
3. Move chat to right panel
4. Add top bar with actions

### Step 5: Add Progress Tracking (1 hour)
1. Implement `calculate_completion()`
2. Update on every save
3. Display in session list
4. Display in IDE top bar

### Step 6: Test Complete Flow (1 hour)
1. Test: Welcome → Workspace → Session List
2. Test: New Session → Template → IDE
3. Test: Open Session → IDE → Close → Session List
4. Test: Progress updates
5. Test: Auto-save

---

## Total Estimated Time: 6-7 hours

---

## Success Criteria

✅ User can navigate from welcome to IDE without confusion
✅ Session selector shows all sessions with progress
✅ IDE has 70/30 split (editor/chat)
✅ Progress percentage updates correctly
✅ No unexpected screen transitions
✅ Auto-save works reliably
✅ Can close session and return to list

---

## Next Action

Start with **Step 1: Create Session Selector** component.
