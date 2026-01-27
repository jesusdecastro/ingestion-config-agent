# Comprehensive UI Redesign Specification

## Executive Summary

Complete redesign of ODCS Agent interface to create a guided, intuitive experience with persistent AI assistance, streaming responses, robust state management, and session persistence.

## Core Principles

### 1. Guided User Journey
**Inspiration**: [Progressive disclosure](https://www.userflow.com/blog/9-best-practices-for-user-onboarding), contextual guidance, clear next steps

**Implementation**:
- Always show next logical step
- Contextual help at every stage
- Progress indicators with clear milestones
- Inline validation and feedback
- Quick wins early in the journey

### 2. Persistent AI Assistant
**Inspiration**: [Real-time streaming chat](https://www.graphlit.com/guides/building-ai-chat-applications), contextual AI assistance

**Implementation**:
- Always-visible right sidebar with AI chat
- Streaming responses (token-by-token)
- Context-aware suggestions based on current section
- Proactive help offers
- Memory of conversation history

### 3. Robust State Management
**Implementation**:
- Single source of truth for application state
- Automatic state synchronization across components
- Undo/redo capability
- State validation before transitions
- Conflict resolution for concurrent edits

### 4. Session Persistence
**Implementation**:
- Auto-save every 30 seconds
- Manual save/load functionality
- Import/export sessions
- Configurable storage location
- Session history and recovery

## Architecture

### Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│ Top Bar: [Logo] [Session] [Save] [Load] [New] [Settings]   │
├──────────┬──────────────────────────────────┬───────────────┤
│          │                                  │               │
│ Sidebar  │      Main Content Area          │  AI Assistant │
│          │                                  │               │
│ - Progress│  ┌────────────────────────────┐ │  ┌─────────┐ │
│ - Nav    │  │                            │ │  │ Chat    │ │
│ - Sections│  │   Form / IDE / Wizard     │ │  │ History │ │
│          │  │                            │ │  │         │ │
│          │  │                            │ │  ├─────────┤ │
│          │  │                            │ │  │ Input   │ │
│          │  └────────────────────────────┘ │  └─────────┘ │
│          │                                  │               │
│          │  [← Previous] [Next →]           │  [Context]    │
└──────────┴──────────────────────────────────┴───────────────┘
```

### Component Hierarchy

```
ODCSApp
├── TopBar
│   ├── SessionManager
│   ├── SaveButton
│   ├── LoadButton
│   ├── NewSessionButton
│   └── SettingsButton
├── MainLayout
│   ├── Sidebar (20%)
│   │   ├── ProgressTracker
│   │   ├── Navigation
│   │   └── QuickActions
│   ├── ContentArea (55%)
│   │   ├── GuidedWizard
│   │   ├── FormBuilder
│   │   ├── CodeIDE
│   │   └── NavigationControls
│   └── AIAssistant (25%)
│       ├── ChatHistory
│       ├── StreamingResponse
│       ├── ChatInput
│       └── ContextPanel
└── StateManager
    ├── SessionState
    ├── ContractState
    ├── UIState
    └── ChatState
```

## Feature Specifications

### 1. Streaming AI Chat

#### Requirements
- Token-by-token streaming display
- Typing indicator while generating
- Smooth animation (50-100ms batching)
- Cancel generation capability
- Error handling and retry

#### Implementation
```python
class StreamingChatComponent:
    def render_streaming_response(self, agent, prompt):
        # Create placeholder for streaming content
        response_container = st.empty()
        accumulated_text = ""
        
        # Stream tokens
        for token in agent.stream_response(prompt):
            accumulated_text += token
            response_container.markdown(accumulated_text)
            time.sleep(0.05)  # 50ms batching
```

#### AgentCore Integration
- Use AgentCore Memory for conversation history
- Use AgentCore Gateway for streaming responses
- Implement proper error handling and fallbacks

### 2. Persistent AI Assistant

#### Context Awareness
```python
class ContextualAIAssistant:
    def get_context(self):
        return {
            "current_section": st.session_state.current_section,
            "completed_sections": st.session_state.completed_sections,
            "current_data": st.session_state.datacontract,
            "validation_errors": st.session_state.validation_errors,
            "user_experience_level": st.session_state.experience_level
        }
    
    def generate_contextual_prompt(self, user_message):
        context = self.get_context()
        return f"""
        User is working on: {context['current_section']}
        Progress: {len(context['completed_sections'])}/5 sections
        Experience level: {context['user_experience_level']}
        
        User message: {user_message}
        
        Provide helpful, contextual assistance.
        """
```

#### Proactive Assistance
- Offer help when user is stuck (no activity for 2 minutes)
- Suggest next steps after completing a section
- Highlight validation errors with fix suggestions
- Provide examples relevant to current section

### 3. Guided User Journey

#### Next Steps Component
```python
def render_next_steps():
    current = st.session_state.current_section
    completed = st.session_state.completed_sections
    
    if not current:
        st.info("👉 Start with Contract Metadata to begin")
    elif current not in completed:
        st.info(f"👉 Complete {current} section to continue")
    else:
        next_section = get_next_section(completed)
        if next_section:
            st.success(f"✅ {current} complete! Next: {next_section}")
            if st.button(f"Go to {next_section} →"):
                st.session_state.current_section = next_section
                st.rerun()
        else:
            st.success("🎉 All sections complete! Ready to export")
```

#### Progress Milestones
- **Milestone 1**: First section completed (20%)
- **Milestone 2**: Half sections completed (50%)
- **Milestone 3**: All required sections (80%)
- **Milestone 4**: Validation passed (100%)

#### Inline Guidance
- Tooltips on every field
- Example values shown
- Validation feedback in real-time
- Links to documentation

### 4. State Management

#### State Structure
```python
@dataclass
class ApplicationState:
    # Session metadata
    session_id: str
    session_name: str
    created_at: datetime
    modified_at: datetime
    
    # User preferences
    experience_level: ExperienceLevel
    storage_location: Path
    auto_save_enabled: bool
    
    # Contract data
    datacontract: Dict[str, Any]
    completed_sections: List[str]
    current_section: Optional[str]
    validation_results: Dict[str, Any]
    
    # UI state
    show_welcome: bool
    active_tab: str
    sidebar_collapsed: bool
    
    # Chat state
    chat_history: List[Dict[str, str]]
    chat_context: Dict[str, Any]
```

#### State Synchronization
```python
class StateManager:
    def __init__(self):
        self.state_file = self.get_state_file_path()
        self.auto_save_interval = 30  # seconds
        self.last_save = time.time()
    
    def sync_state(self):
        """Synchronize state across all components."""
        # Update session state from file if modified externally
        if self.state_file.exists():
            file_mtime = self.state_file.stat().st_mtime
            if file_mtime > self.last_save:
                self.load_state()
        
        # Auto-save if interval elapsed
        if time.time() - self.last_save > self.auto_save_interval:
            self.save_state()
    
    def save_state(self):
        """Save current state to file."""
        state = self.get_current_state()
        with open(self.state_file, 'w') as f:
            json.dump(state, f, indent=2)
        self.last_save = time.time()
    
    def load_state(self):
        """Load state from file."""
        with open(self.state_file, 'r') as f:
            state = json.load(f)
        self.apply_state(state)
```

### 5. Session Management

#### Session Operations
```python
class SessionManager:
    def __init__(self, storage_dir: Path):
        self.storage_dir = storage_dir
        self.sessions_dir = storage_dir / "sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
    
    def create_new_session(self, name: str) -> str:
        """Create a new session."""
        session_id = str(uuid.uuid4())
        session_file = self.sessions_dir / f"{session_id}.json"
        
        session_data = {
            "id": session_id,
            "name": name,
            "created_at": datetime.now().isoformat(),
            "datacontract": {},
            "completed_sections": [],
            "chat_history": []
        }
        
        with open(session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        return session_id
    
    def load_session(self, session_id: str):
        """Load an existing session."""
        session_file = self.sessions_dir / f"{session_id}.json"
        with open(session_file, 'r') as f:
            return json.load(f)
    
    def list_sessions(self) -> List[Dict]:
        """List all available sessions."""
        sessions = []
        for session_file in self.sessions_dir.glob("*.json"):
            with open(session_file, 'r') as f:
                data = json.load(f)
                sessions.append({
                    "id": data["id"],
                    "name": data["name"],
                    "created_at": data["created_at"],
                    "modified_at": session_file.stat().st_mtime
                })
        return sorted(sessions, key=lambda x: x["modified_at"], reverse=True)
    
    def export_session(self, session_id: str, export_path: Path):
        """Export session to a file."""
        session_data = self.load_session(session_id)
        with open(export_path, 'w') as f:
            json.dump(session_data, f, indent=2)
    
    def import_session(self, import_path: Path) -> str:
        """Import session from a file."""
        with open(import_path, 'r') as f:
            session_data = json.load(f)
        
        # Generate new session ID
        new_id = str(uuid.uuid4())
        session_data["id"] = new_id
        session_data["imported_at"] = datetime.now().isoformat()
        
        session_file = self.sessions_dir / f"{new_id}.json"
        with open(session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        return new_id
```

#### Top Bar UI
```python
def render_top_bar():
    col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 1, 1, 1, 1])
    
    with col1:
        st.markdown("### ODCS Agent")
    
    with col2:
        current_session = st.session_state.get("session_name", "Untitled")
        st.markdown(f"**Session:** {current_session}")
    
    with col3:
        if st.button("💾 Save"):
            save_current_session()
            st.success("Saved!")
    
    with col4:
        if st.button("📁 Load"):
            show_load_dialog()
    
    with col5:
        if st.button("🆕 New"):
            if confirm_new_session():
                create_new_session()
    
    with col6:
        if st.button("⚙️ Settings"):
            show_settings_dialog()
```

### 6. Configurable Storage

#### Settings Dialog
```python
def render_settings_dialog():
    st.markdown("### Settings")
    
    # Storage location
    current_storage = st.session_state.get("storage_location", 
                                          Path.home() / ".odcs_agent")
    
    new_storage = st.text_input(
        "Storage Location",
        value=str(current_storage),
        help="Where to store sessions and data"
    )
    
    if st.button("Browse..."):
        # Show file picker
        selected_dir = show_directory_picker()
        if selected_dir:
            new_storage = selected_dir
    
    # Auto-save settings
    auto_save = st.checkbox(
        "Auto-save every 30 seconds",
        value=st.session_state.get("auto_save_enabled", True)
    )
    
    # Apply settings
    if st.button("Apply"):
        st.session_state.storage_location = Path(new_storage)
        st.session_state.auto_save_enabled = auto_save
        save_settings()
        st.success("Settings saved!")
```

## Implementation Plan

### Phase 1: Core Infrastructure (Week 1)
1. Implement new state management system
2. Create session manager with save/load
3. Build top bar with session controls
4. Add configurable storage

### Phase 2: AI Assistant (Week 2)
1. Integrate AgentCore for streaming
2. Build persistent right sidebar chat
3. Implement context-aware prompts
4. Add proactive assistance

### Phase 3: Guided Journey (Week 3)
1. Add next steps component
2. Implement progress milestones
3. Add inline guidance
4. Create contextual help

### Phase 4: Polish & Testing (Week 4)
1. Performance optimization
2. Error handling
3. User testing
4. Documentation

## Success Metrics

### User Experience
- Time to first value: < 5 minutes
- Section completion rate: > 80%
- User satisfaction: > 4.5/5

### Technical
- State sync latency: < 100ms
- Streaming response TTFT: < 500ms
- Auto-save reliability: 99.9%
- Session load time: < 2 seconds

## References

- [Progressive Disclosure Best Practices](https://www.userflow.com/blog/9-best-practices-for-user-onboarding)
- [Streaming LLM Responses Guide](https://www.graphlit.com/guides/building-ai-chat-applications)
- [Real-Time State Management](https://blog.logrocket.com/building-real-time-state-management-react-fluent-state)
- [AgentCore Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html)
