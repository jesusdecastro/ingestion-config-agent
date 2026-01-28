# IDE + Chatbot Integration Guide

**Audience**: Users and developers  
**Purpose**: Understand how the AI chatbot integrates with the IDE editor

## Overview

The ODCS IDE combines a **code editor** with an **AI chatbot assistant** to help you create DataContracts. The chatbot can read your current contract, suggest improvements, and propose changes.

## How It Works

### 1. The Chatbot Can See Your Editor

When you ask the chatbot a question, it automatically sees:
- Your current DataContract content (YAML/JSON)
- Which section you're working on
- Your session metadata

**Example**:
```
You: "What's missing in my contract?"
Bot: "I can see you have metadata and scheduling sections. 
      You're missing the servers section which is required."
```

### 2. The Chatbot Can Propose Changes

When you ask the chatbot to modify your contract, it:
1. Analyzes your current content
2. Generates the modified version
3. Validates the changes
4. **Proposes the changes for your review**

**Important**: Changes are NOT applied automatically. You must review and accept them.

### 3. The Approval Workflow

When the chatbot proposes changes, you'll see:

```
┌─────────────────────────────────────────┐
│  📝 Editor Changes Ready for Review     │
└─────────────────────────────────────────┘

Changes: Added servers section with Databricks configuration

[✅ Accept Changes]  [❌ Reject Changes]

📋 Preview Changes (click to expand)
```

**Your options**:
- **Accept Changes**: Apply the proposed changes to your editor
- **Reject Changes**: Keep your current content unchanged
- **Preview Changes**: See a side-by-side comparison

## Common Scenarios

### Scenario 1: Adding a New Section

**You**: "Add a servers section with Databricks configuration"

**Bot**: 
```
I've prepared changes to add a servers section with Databricks Unity Catalog configuration.

Review the proposed changes below and click 'Accept Changes' to apply them to the editor.
```

**What happens**:
1. Bot generates complete contract with new servers section
2. Bot validates the modified contract
3. Approval UI appears in chat
4. You review and click "Accept Changes"
5. Editor updates with new content
6. "Unsaved changes" indicator appears

### Scenario 2: Fixing Validation Errors

**You**: "Fix the validation errors"

**Bot**:
```
I found 3 validation errors:
1. Contract ID is required
2. Version must follow semantic versioning
3. Owner email is invalid

I've prepared fixes for all errors. Review the changes below.
```

**What happens**:
1. Bot identifies all errors
2. Bot generates corrected contract
3. Bot validates the fixes
4. Approval UI appears
5. You accept or reject the fixes

### Scenario 3: Getting Help Without Changes

**You**: "What fields are required in the metadata section?"

**Bot**:
```
The metadata section requires:
- api_version: ODCS specification version
- kind: Must be "DataContract"
- id: Unique contract identifier
- version: Contract version (semantic versioning)
- status: draft, active, or deprecated
- owner: Responsible team
- contact: Support email
```

**What happens**:
- Bot provides information only
- No changes proposed
- No approval UI appears
- Editor remains unchanged

## What Can Go Wrong?

### Issue 1: Changes Not Appearing

**Symptom**: Bot says "changes prepared" but editor looks the same

**Cause**: You haven't accepted the changes yet

**Solution**: 
1. Scroll down in the chat
2. Look for the red "Editor Changes Ready for Review" banner
3. Click "Accept Changes"

### Issue 2: Bot Says "Update Complete" But Nothing Changed

**This should NOT happen anymore**. The bot has been updated to say:
- ✅ "Review the proposed changes below and click Accept"
- ❌ NOT "Update complete" or "Changes applied"

If you see this, it's a bug. Report it.

### Issue 3: Can't Find Approval UI

**Symptom**: Bot proposed changes but you can't find the approval buttons

**Solution**:
1. Scroll to the bottom of the chat
2. Look for the prominent red banner
3. The approval UI is always after the bot's message

### Issue 4: Accepted Changes But Editor Didn't Update

**Possible causes**:
1. Browser didn't refresh - try clicking in the editor
2. Session state issue - try saving and reloading
3. Large content - may take a moment to update

**Solution**: 
1. Check if "Unsaved changes" indicator appeared
2. Try clicking in the editor to trigger refresh
3. If still not working, reject and try again

### Issue 5: Bot Modified Wrong Section

**Symptom**: Bot changed something you didn't ask for

**Solution**:
1. Click "Reject Changes"
2. Be more specific in your request
3. Example: "Add description to metadata section only"

## Best Practices

### 1. Be Specific in Requests

❌ **Vague**: "Add some fields"
✅ **Specific**: "Add description and tags fields to the metadata section"

### 2. Review Before Accepting

Always preview changes before accepting:
1. Click "Preview Changes" expander
2. Review the side-by-side diff
3. Verify the changes match your request
4. Then click Accept or Reject

### 3. Save After Accepting

After accepting changes:
1. Review the updated editor content
2. Click "Save" button to persist changes
3. Don't close the session without saving

### 4. Use Validation Frequently

Ask the bot to validate:
- "Validate my contract"
- "Check for errors"
- "Is this section complete?"

### 5. Iterate Incrementally

Build your contract step by step:
1. Start with metadata
2. Add scheduling
3. Add servers
4. Add technical ingestion
5. Validate at each step

## Advanced Features

### Multi-Language Support

The bot detects your language automatically:
- English: "Add a description field"
- Spanish: "Añade un campo de descripción"
- French: "Ajoute un champ de description"

### Context Awareness

The bot remembers your conversation:
```
You: "Add a description field"
Bot: [proposes changes]
You: "Also add tags"
Bot: "I'll add tags to the metadata section we just modified"
```

### Validation Integration

The bot validates before proposing:
- Invalid changes are fixed automatically
- Validation results are shown
- You see errors before accepting

## Troubleshooting Checklist

If something isn't working:

- [ ] Is the bot status "Connected" (green)?
- [ ] Did you scroll down to see the approval UI?
- [ ] Did you click "Accept Changes"?
- [ ] Is there an error message in the chat?
- [ ] Did you try refreshing the page?
- [ ] Is your session still active?

## Technical Details

### How Changes Flow

```
User Request
    ↓
Bot Analyzes Current Content
    ↓
Bot Generates Modified Content
    ↓
Bot Validates Modified Content
    ↓
Bot Stores in _modified_content
    ↓
Streaming Returns Complete Event
    ↓
Chat Captures modified_content
    ↓
Approval UI Renders
    ↓
User Clicks Accept
    ↓
session_data["content"] = new_content
    ↓
Editor Updates
    ↓
Unsaved Changes Flag Set
```

### Why Approval is Required

**Safety**: Production DataContracts are critical infrastructure
- Prevents accidental overwrites
- Allows review before applying
- Provides undo mechanism (reject)
- Maintains user control

**Transparency**: You see exactly what will change
- Side-by-side diff
- Clear explanation of changes
- Validation results included

**Flexibility**: You can modify the request
- Reject and ask for different changes
- Iterate on the proposal
- Fine-tune the result

## Future Enhancements

Planned improvements:
1. **Diff Highlighting**: Color-coded changes in preview
2. **Undo Stack**: Revert accepted changes
3. **Auto-save**: Save after accepting changes
4. **Keyboard Shortcuts**: Accept with Ctrl+Enter
5. **Change History**: Track all modifications

## Getting Help

If you encounter issues:
1. Check this guide first
2. Look at the chat for error messages
3. Try the troubleshooting checklist
4. Check the logs: `logs/odcs_ide.log`
5. Report bugs with:
   - What you asked the bot
   - What you expected
   - What actually happened
   - Screenshots if possible

## Summary

The IDE + Chatbot integration is designed to be:
- **Safe**: You control what changes are applied
- **Transparent**: You see exactly what will change
- **Helpful**: Bot assists but you decide
- **Reliable**: Validation ensures correctness

**Key Takeaway**: The bot proposes, you decide. Always review changes before accepting.
