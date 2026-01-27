# ODCS IDE Quick Start Guide

## Welcome to ODCS IDE

ODCS IDE is a professional, AI-powered development environment for creating and managing ODCS DataContracts. Think of it as VSCode, but specifically designed for ODCS contracts.

## Getting Started

### 1. Launch the IDE

```bash
# Using make.ps1 (recommended)
.\make.ps1 run

# Or directly
streamlit run streamlit_entry.py
```

The IDE will open in your browser at `http://localhost:8501`

### 2. Configure Storage Path

On first launch, you'll see the storage configuration screen:

1. **Enter a storage path** - This is where your contracts and sessions will be saved
   - Default: `C:\Users\YourName\odcs-workspace`
   - Or choose any location you prefer

2. **Click "Configure"** - The IDE will create the workspace structure:
   ```
   your-workspace/
   ├── sessions/      # Your work sessions
   ├── templates/     # Custom templates
   └── exports/       # Exported contracts
   ```

3. **You're ready!** - The welcome screen will now show

### 3. Create Your First Contract

#### Option A: Start from Template

1. Click **"New Session"**
2. Choose a template:
   - **Blank Contract** - Minimal structure
   - **Basic Template** - Common fields pre-filled
   - **Batch Processing** - Daily batch pipeline
   - **Real-time Streaming** - Kafka/streaming setup
   - **Incremental Load** - CDC/incremental updates

3. Click **"Use Template"**

#### Option B: Start from Scratch

1. Click **"New Session"**
2. Click **"Start from Scratch"**
3. Begin with a minimal YAML structure

### 4. Using the IDE

The IDE has a split-pane layout:

```
┌─────────────────────────────────────────────────────────┐
│ Session Info | Progress | Export | Home                 │
├──────────────────────────────────┬─────────────────────┤
│                                  │                     │
│  Editor (70%)                    │  AI Chat (30%)      │
│  ┌────────────────────────────┐  │  ┌───────────────┐ │
│  │ Format: [YAML] [JSON]      │  │  │ Chat History  │ │
│  │ [Save] [Validate]          │  │  │               │ │
│  ├────────────────────────────┤  │  │               │ │
│  │                            │  │  │               │ │
│  │  Your contract here...     │  │  └───────────────┘ │
│  │                            │  │  Quick Actions:    │
│  │                            │  │  [Suggest]         │
│  │                            │  │  [Explain]         │
│  └────────────────────────────┘  │  [Complete]        │
│  ┌────────────────────────────┐  │  [Review]          │
│  │ Validation                 │  │                    │
│  │ ✓ Contract is valid        │  │  Ask a question:   │
│  └────────────────────────────┘  │  [Text input]      │
│                                  │  [Send]            │
└──────────────────────────────────┴─────────────────────┘
```

#### Left Side: Editor

**Top Section - Code Editor:**
- Type your YAML or JSON contract
- Switch formats anytime with the dropdown
- Auto-converts between YAML ↔ JSON
- Syntax highlighting (coming soon)

**Bottom Section - Validation:**
- Real-time error checking
- Shows missing required fields
- Warns about best practices
- Click "Validate" to check manually

#### Right Side: AI Assistant

**Chat History:**
- See all your conversations
- Context is preserved
- Scrolls automatically

**Quick Actions:**
- **Suggest** - "What should I work on next?"
- **Explain** - "Explain this section"
- **Complete** - "Help me finish this"
- **Review** - "Review my contract"

**Chat Input:**
- Ask any question about ODCS
- Get code examples
- Request explanations
- Ask for best practices

### 5. Working with the AI

#### Example Conversations

**Getting Started:**
```
You: How do I configure daily batch scheduling?

AI: To configure daily batch scheduling, add this to your contract:

scheduling:
  scheduler: airflow
  schedule:
    frequency: daily
    time: "02:00"
  timeout: 3600
  retry_count: 3

This runs at 2 AM daily with 1-hour timeout and 3 retries.
```

**Explaining Sections:**
```
You: What's the difference between snapshot and accumulation?

AI: Great question!

- Snapshot: Full reload every time. Replaces all data.
  Use for: Small tables, dimension tables

- Accumulation: Appends new data. Keeps history.
  Use for: Event logs, transaction history, audit trails

Example:
ingestion:
  type: accumulation  # or snapshot
  mode: incremental
```

**Code Review:**
```
You: Review my contract

AI: Looking at your contract:

✓ Good:
- Proper metadata structure
- Scheduling configured
- Source/target defined

⚠ Suggestions:
1. Add retry_count to scheduling
2. Consider partitioning for large datasets
3. Add description to metadata

Would you like me to show examples?
```

### 6. Saving Your Work

#### Auto-Save
- Saves automatically every 30 seconds
- No action needed
- See "Last saved" in top bar

#### Manual Save
- Click **"Save"** button anytime
- Saves immediately
- Shows confirmation

#### What Gets Saved
- Contract content (YAML/JSON)
- Chat history
- Session metadata
- Progress percentage

### 7. Returning to Your Work

1. **Launch IDE** - Opens to welcome screen
2. **See Recent Sessions** - Listed with:
   - Session name
   - Last modified date
   - Progress percentage
3. **Click "Open"** - Resumes exactly where you left off
4. **Chat history preserved** - All conversations available

### 8. Exporting Contracts

1. Click **"Export"** button
2. Choose format:
   - YAML (recommended)
   - JSON
3. File downloads to your browser
4. Also saved in `workspace/exports/`

## Tips & Tricks

### Keyboard Shortcuts
- `Ctrl+S` - Save (in editor)
- `Ctrl+Enter` - Send chat message
- `Esc` - Clear chat input

### Best Practices

**Start Simple:**
1. Begin with minimal template
2. Add sections incrementally
3. Validate frequently
4. Ask AI for help

**Use the AI:**
- Don't guess - ask!
- Request examples
- Get explanations
- Review your work

**Organize Sessions:**
- Use descriptive names
- One contract per session
- Export when complete
- Keep workspace clean

### Common Workflows

**Creating a Batch Pipeline:**
```
1. New Session → Batch Processing template
2. Update metadata (id, owner, description)
3. Configure source (database, table)
4. Configure target (S3 path, format)
5. Set schedule (daily, time)
6. Validate
7. Export
```

**Converting Existing Contract:**
```
1. New Session → Blank template
2. Paste your existing YAML
3. Click Validate
4. Fix any errors (AI can help)
5. Use AI to improve
6. Export updated version
```

**Learning ODCS:**
```
1. New Session → Complete Example
2. Read through the template
3. Ask AI to explain sections
4. Modify and experiment
5. See validation feedback
6. Learn by doing
```

## Troubleshooting

### IDE Won't Start
```bash
# Check Python version
python --version  # Should be 3.11+

# Reinstall dependencies
.\make.ps1 install

# Check logs
cat logs/odcs_ide.log
```

### Storage Path Issues
- Ensure path is writable
- Use absolute paths
- Avoid special characters
- Check disk space

### AI Not Responding
- Check AWS credentials
- Verify Bedrock access
- See logs for errors
- Try restarting IDE

### Validation Errors
- Read error messages carefully
- Ask AI for help
- Check ODCS documentation
- Compare with templates

## Advanced Features

### Custom Templates

Save your own templates:
```
1. Create a great contract
2. Export to YAML
3. Save in workspace/templates/
4. Appears in template selector
```

### Format Conversion

Switch between YAML and JSON:
```
1. Select format from dropdown
2. Content auto-converts
3. Preserves all data
4. No manual conversion needed
```

### Session Management

Organize your work:
```
- Rename sessions (edit metadata)
- Delete old sessions
- Export for backup
- Import from files
```

## Getting Help

### In the IDE
- Use AI chat for questions
- Click "Explain" for section help
- Check validation messages
- Review templates

### Documentation
- Architecture: `docs/design/odcs-ide-architecture.md`
- Status: `docs/status/odcs-ide-implementation-2026-01-26.md`

### Support
- GitHub Issues: Report bugs
- Team Chat: Ask questions
- Documentation: Read guides

## Next Steps

Now that you know the basics:

1. **Create your first contract** - Start with a template
2. **Experiment with AI** - Ask lots of questions
3. **Try different templates** - See what's possible
4. **Build real contracts** - Apply to your projects
5. **Share feedback** - Help us improve

Welcome to ODCS IDE - happy contracting! 🚀
