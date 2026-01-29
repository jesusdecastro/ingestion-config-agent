# Diff Viewer Implementation - GitHub-Style

**Date**: 2026-01-29  
**Component**: React IDE - DiffViewer  
**Status**: ✅ IMPLEMENTED

## Overview

GitHub-style diff viewer for reviewing agent proposals with visual indicators for additions, deletions, and unchanged lines.

## Features

### 1. Visual Diff Display

```
┌─────────────────────────────────────────────────┐
│ 📄 Proposed Changes    +5 additions  −2 deletions│
├─────────────────────────────────────────────────┤
│ Old │ New │   │ Content                         │
├─────┼─────┼───┼─────────────────────────────────┤
│  1  │  1  │   │ metadata:                       │ ← Unchanged
│  2  │  2  │   │   id: "customer_pipeline"       │
│  3  │     │ − │   version: "1.0.0"              │ ← Deleted (red)
│     │  3  │ + │   version: "2.0.0"              │ ← Added (green)
│  4  │  4  │   │   owner: "data-team"            │
│     │  5  │ + │   contact: "team@company.com"   │ ← Added (green)
└─────┴─────┴───┴─────────────────────────────────┘
```

### 2. Color Coding

- **Green background** (🟢): Added lines
- **Red background** (🔴): Deleted lines
- **White background** (⚪): Unchanged lines
- **Hover effect**: Slightly darker background

### 3. Line Numbers

- **Old line numbers**: Left column (for deletions and unchanged)
- **New line numbers**: Middle column (for additions and unchanged)
- **Empty cells**: For lines that don't exist in that version

### 4. Change Indicators

- **+**: Addition (green)
- **−**: Deletion (red)
- **Empty**: Unchanged

## User Flow

### 1. Agent Generates Proposal

```
Agent → Python Bridge → Node API → React UI
                                      ↓
                            pendingApproval state
```

### 2. Compact Banner Appears

```
┌──────────────────────────────────────────────────┐
│ 🔴 Agent Proposal Ready                          │
│    Added metadata fields                         │
│                                                  │
│  [Review Changes] [Accept] [Reject]              │
└──────────────────────────────────────────────────┘
```

### 3. User Clicks "Review Changes"

Modal opens with full diff viewer

### 4. User Reviews Diff

- Scrolls through changes
- Sees exactly what will be added/removed
- Understands impact of changes

### 5. User Accepts or Rejects

- **Accept**: Content updates in editor
- **Reject**: Proposal discarded, editor unchanged

## Implementation Details

### DiffViewer Component

```typescript
interface DiffViewerProps {
  oldContent: string;    // Current editor content
  newContent: string;    // Proposed content
  format: 'json' | 'yaml';
}
```

### Diff Calculation

Uses `diff` library (same as GitHub):

```typescript
import * as Diff from 'diff';

const changes = Diff.diffLines(oldContent, newContent);
```

### Line Processing

```typescript
changes.forEach((change) => {
  if (change.added) {
    // Green background, + indicator
    result.push({ type: 'added', content: line });
  } else if (change.removed) {
    // Red background, − indicator
    result.push({ type: 'removed', content: line });
  } else {
    // White background, no indicator
    result.push({ type: 'unchanged', content: line });
  }
});
```

### Special Case: Empty Editor

```typescript
// If no old content, show everything as added
if (!oldContent || oldContent.trim() === '') {
  return lines.map(line => ({
    type: 'added',
    content: line,
    newLineNumber: idx + 1,
  }));
}
```

**Result**: All lines shown with green background (new contract)

## UI Components

### 1. Compact Banner

```tsx
<div className="bg-gradient-to-r from-red-50 to-orange-50 border-b-2 border-red-500">
  <div className="flex items-center justify-between">
    {/* Icon + Info */}
    <div className="flex items-center gap-3">
      <div className="w-10 h-10 rounded-full bg-red-600">
        <svg>...</svg>
      </div>
      <div>
        <h3>Agent Proposal Ready</h3>
        <p>{reason}</p>
      </div>
    </div>
    
    {/* Actions */}
    <div className="flex gap-2">
      <button onClick={showDiff}>Review Changes</button>
      <button onClick={accept}>Accept</button>
      <button onClick={reject}>Reject</button>
    </div>
  </div>
</div>
```

### 2. Diff Modal

```tsx
<div className="fixed inset-0 bg-black bg-opacity-50 z-50">
  <div className="bg-white rounded-xl w-full max-w-6xl h-[90vh]">
    {/* Header */}
    <div className="border-b">
      <h2>Review Proposed Changes</h2>
      <p>{reason}</p>
    </div>
    
    {/* Diff Viewer */}
    <DiffViewer oldContent={current} newContent={proposed} />
    
    {/* Footer */}
    <div className="border-t flex justify-end gap-3">
      <button onClick={close}>Close</button>
      <button onClick={reject}>Reject</button>
      <button onClick={accept}>Accept</button>
    </div>
  </div>
</div>
```

### 3. Diff Table

```tsx
<table className="w-full border-collapse font-mono text-xs">
  <tbody>
    {diffLines.map((line) => (
      <tr className={line.type === 'added' ? 'bg-green-50' : 'bg-red-50'}>
        <td>{line.oldLineNumber}</td>
        <td>{line.newLineNumber}</td>
        <td>{line.type === 'added' ? '+' : '−'}</td>
        <td>{line.content}</td>
      </tr>
    ))}
  </tbody>
</table>
```

## Color Palette

### Green (Additions)

```css
bg-green-50    /* Background */
bg-green-100   /* Line numbers background */
text-green-700 /* Line numbers text */
text-green-900 /* Content text */
hover:bg-green-100 /* Hover state */
```

### Red (Deletions)

```css
bg-red-50      /* Background */
bg-red-100     /* Line numbers background */
text-red-700   /* Line numbers text */
text-red-900   /* Content text */
hover:bg-red-100 /* Hover state */
```

### Gray (Unchanged)

```css
bg-gray-50     /* Line numbers background */
text-gray-500  /* Line numbers text */
text-gray-800  /* Content text */
hover:bg-gray-50 /* Hover state */
```

## Statistics Display

```tsx
<div className="flex items-center gap-3">
  {stats.added > 0 && (
    <div className="text-green-700">
      <span>+</span>
      <span>{stats.added} additions</span>
    </div>
  )}
  {stats.removed > 0 && (
    <div className="text-red-700">
      <span>−</span>
      <span>{stats.removed} deletions</span>
    </div>
  )}
</div>
```

## Responsive Design

### Desktop (> 1024px)

- Modal: 90% viewport height, max-width 6xl (1152px)
- Full diff table visible
- All columns displayed

### Tablet (768px - 1024px)

- Modal: 90% viewport height, max-width 4xl (896px)
- Scrollable diff table
- All columns displayed

### Mobile (< 768px)

- Modal: Full screen
- Scrollable diff table
- Consider hiding old line numbers to save space

## Keyboard Shortcuts

Future enhancement:

```typescript
useEffect(() => {
  const handleKeyPress = (e: KeyboardEvent) => {
    if (e.key === 'Escape') {
      setShowDiff(false);
    } else if (e.key === 'Enter' && e.ctrlKey) {
      acceptApproval();
    }
  };
  
  window.addEventListener('keydown', handleKeyPress);
  return () => window.removeEventListener('keydown', handleKeyPress);
}, []);
```

- **Esc**: Close modal
- **Ctrl+Enter**: Accept changes
- **Ctrl+Backspace**: Reject changes

## Performance Considerations

### Large Diffs

For contracts with > 1000 lines:

```typescript
// Virtualize the diff table
import { FixedSizeList } from 'react-window';

<FixedSizeList
  height={600}
  itemCount={diffLines.length}
  itemSize={20}
>
  {({ index, style }) => (
    <div style={style}>
      {renderDiffLine(diffLines[index])}
    </div>
  )}
</FixedSizeList>
```

### Diff Calculation

Memoized to avoid recalculation:

```typescript
const diffLines = useMemo(() => {
  return calculateDiff(oldContent, newContent);
}, [oldContent, newContent]);
```

## Testing

### Unit Tests

```typescript
describe('DiffViewer', () => {
  it('shows all lines as added when no old content', () => {
    render(<DiffViewer oldContent="" newContent="line1\nline2" />);
    expect(screen.getAllByText('+')).toHaveLength(2);
  });
  
  it('calculates additions and deletions correctly', () => {
    render(<DiffViewer oldContent="old" newContent="new" />);
    expect(screen.getByText('−')).toBeInTheDocument();
    expect(screen.getByText('+')).toBeInTheDocument();
  });
});
```

### Integration Tests

```typescript
describe('ApprovalBanner with DiffViewer', () => {
  it('opens diff modal on review click', () => {
    render(<ApprovalBanner />);
    fireEvent.click(screen.getByText('Review Changes'));
    expect(screen.getByText('Review Proposed Changes')).toBeInTheDocument();
  });
  
  it('accepts changes and closes modal', () => {
    render(<ApprovalBanner />);
    fireEvent.click(screen.getByText('Review Changes'));
    fireEvent.click(screen.getByText('Accept Changes'));
    expect(screen.queryByText('Review Proposed Changes')).not.toBeInTheDocument();
  });
});
```

## Benefits

1. **Clear Visual Feedback**: Users see exactly what changes
2. **GitHub Familiarity**: Developers recognize the pattern
3. **Confidence**: Review before accepting reduces errors
4. **Transparency**: No hidden changes
5. **Better UX**: Professional, polished interface

## Future Enhancements

### 1. Syntax Highlighting

```typescript
import Prism from 'prismjs';

const highlightedContent = Prism.highlight(
  line.content,
  Prism.languages[format],
  format
);
```

### 2. Inline Comments

Allow users to comment on specific lines:

```tsx
<td>
  <button onClick={() => addComment(lineNumber)}>
    💬 Comment
  </button>
</td>
```

### 3. Split View

Show old and new side-by-side:

```
┌─────────────────┬─────────────────┐
│ Old Version     │ New Version     │
├─────────────────┼─────────────────┤
│ version: "1.0.0"│ version: "2.0.0"│
└─────────────────┴─────────────────┘
```

### 4. Collapse Unchanged

Hide unchanged sections, show only changes:

```
... 50 unchanged lines ...
+ new line
- old line
... 30 unchanged lines ...
```

## Files Modified

- `apps/web/src/components/DiffViewer.tsx` - New component
- `apps/web/src/components/ApprovalBanner.tsx` - Updated with modal
- `docs/development/diff-viewer-implementation.md` - This file
