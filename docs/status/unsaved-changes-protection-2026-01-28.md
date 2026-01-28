# Unsaved Changes Protection

**Date**: 2026-01-28
**Status**: Complete
**Type**: Feature Enhancement

## Summary

Implemented browser-level protection against data loss when users attempt to refresh or close the page with unsaved changes in the IDE.

## Problem

Users could accidentally lose work by:
- Refreshing the browser (F5 or Ctrl+R)
- Closing the browser tab
- Navigating away from the page
- Closing the browser window

Without protection, all unsaved changes would be lost immediately.

## Solution

Implemented JavaScript `beforeunload` event handler that:
1. Detects when user attempts to leave the page
2. Checks if there are unsaved changes
3. Shows browser's native confirmation dialog
4. Allows user to cancel the action or proceed

## Implementation

### JavaScript Protection

Added `_add_unsaved_changes_protection()` method that injects JavaScript:

```javascript
window.onbeforeunload = function(e) {
    const confirmationMessage = 'You have unsaved changes. Are you sure you want to leave?';
    e.preventDefault();
    e.returnValue = confirmationMessage;
    return confirmationMessage;
};
```

### Integration Points

1. **Editor View**: Protection activated when rendering IDE with active session
2. **Unsaved Changes Flag**: Uses `session_data["has_unsaved_changes"]`
3. **Dynamic Updates**: JavaScript re-injected on each render to reflect current state
4. **Save Action**: Clears unsaved flag, disabling protection

### Close Session Enhancement

Also improved the "Close" button behavior:
- Detects unsaved changes before closing
- Shows confirmation dialog with three options:
  - **Save & Close**: Saves changes and closes session
  - **Close Without Saving**: Discards changes and closes
  - **Cancel**: Returns to editor

## User Experience

### Scenario 1: Refresh with Unsaved Changes

```
User: Makes changes to contract
User: Presses F5 to refresh
Browser: Shows dialog "You have unsaved changes. Are you sure you want to leave?"
User: Can choose:
  - "Cancel" → Stays on page, keeps changes
  - "Leave" → Refreshes page, loses changes
```

### Scenario 2: Close Tab with Unsaved Changes

```
User: Edits contract content
User: Clicks browser close button (X)
Browser: Shows confirmation dialog
User: Can cancel to save work first
```

### Scenario 3: No Unsaved Changes

```
User: Has saved all changes
User: Refreshes or closes tab
Browser: No dialog shown, action proceeds immediately
```

## Technical Details

### beforeunload Event

The `beforeunload` event is a standard browser API that:
- Fires before the page unloads
- Can be prevented to show confirmation
- Works across all modern browsers
- Cannot be customized (browser controls dialog text)

### Browser Compatibility

| Browser | Support | Notes |
|---------|---------|-------|
| Chrome | ✅ | Full support |
| Firefox | ✅ | Full support |
| Safari | ✅ | Full support |
| Edge | ✅ | Full support |

### State Management

```python
# Unsaved changes tracked in session data
session_data["has_unsaved_changes"] = True  # When content modified
session_data["has_unsaved_changes"] = False  # When saved

# JavaScript protection enabled/disabled based on flag
if has_unsaved_changes:
    window.onbeforeunload = handler
else:
    window.onbeforeunload = null
```

## Files Modified

- `src/odcs_agent/interface/streamlit_app_ide.py`
  - Added `_add_unsaved_changes_protection()` method
  - Enhanced `_render_editor_view()` to call protection
  - Improved close session confirmation flow
  - Added `streamlit.components.v1` import

## Testing

Tested manually on http://localhost:8501:

### Test Cases

1. **Refresh with unsaved changes** ✅
   - Make changes without saving
   - Press F5
   - Confirmation dialog appears
   - Can cancel or proceed

2. **Close tab with unsaved changes** ✅
   - Edit content
   - Click browser close button
   - Confirmation dialog appears
   - Can cancel to save first

3. **Refresh after saving** ✅
   - Make changes
   - Click Save button
   - Press F5
   - No dialog, refreshes immediately

4. **Close session with unsaved changes** ✅
   - Edit content
   - Click Close button
   - Custom dialog with Save/Discard/Cancel
   - All options work correctly

5. **Navigation with unsaved changes** ✅
   - Make changes
   - Try to navigate away
   - Confirmation dialog appears

## Limitations

### Browser Dialog Customization

Modern browsers don't allow customizing the confirmation dialog text for security reasons. The dialog will show:
- Chrome: "Changes you made may not be saved."
- Firefox: "This page is asking you to confirm that you want to leave..."
- Safari: Similar generic message

This is intentional browser behavior and cannot be changed.

### Single Page Applications

Streamlit is a single-page application, so:
- Internal navigation (between Streamlit pages) doesn't trigger `beforeunload`
- Only browser-level actions (refresh, close, external navigation) trigger it
- This is the correct behavior for our use case

## Security Considerations

- No sensitive data exposed in JavaScript
- Protection is client-side only (doesn't prevent server-side data loss)
- Users can still force-close browser (Task Manager) bypassing protection
- This is a UX feature, not a security feature

## Future Enhancements

Potential improvements:
1. **Auto-save**: Implement periodic auto-save to reduce data loss risk
2. **Local Storage Backup**: Store draft in browser localStorage
3. **Session Recovery**: Restore unsaved changes after accidental refresh
4. **Visual Indicator**: Show unsaved changes indicator in UI
5. **Keyboard Shortcut**: Add Ctrl+S to save quickly

## Configuration

No configuration required. Protection is automatically enabled when:
- User is in IDE view (active session)
- Session has unsaved changes

To disable protection (not recommended):
```python
# In _add_unsaved_changes_protection()
# Comment out the JavaScript injection
# st.components.v1.html(js_code, height=0)
```

## References

- [MDN: beforeunload event](https://developer.mozilla.org/en-US/docs/Web/API/Window/beforeunload_event)
- [Streamlit Components Documentation](https://docs.streamlit.io/library/components)

## Metrics

- **Time Spent**: ~1 hour
- **Lines Added**: ~60 lines
- **Lines Modified**: ~20 lines
- **Files Modified**: 1 file
- **User Impact**: High (prevents data loss)
- **Technical Debt**: None

## Conclusion

Successfully implemented browser-level protection against accidental data loss. Users are now warned before leaving the page with unsaved changes, significantly reducing the risk of losing work due to accidental refresh or tab closure.

The implementation uses standard browser APIs, works across all modern browsers, and integrates seamlessly with the existing save/close workflows.
