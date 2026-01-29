# Live Validation Implementation

**Date**: 2026-01-29  
**Component**: React IDE - CodeEditor  
**Status**: ✅ IMPLEMENTED

## Overview

Real-time ODCS contract validation in the React IDE using Pydantic models via Python bridge.

## How It Works

### 1. Auto-Validation on Edit

```typescript
// Debounced validation (1 second after user stops typing)
useEffect(() => {
  const timer = setTimeout(async () => {
    const result = await api.validate(content, format);
    // Update validation state
  }, 1000);
  
  return () => clearTimeout(timer);
}, [content, format]);
```

**Trigger**: User edits content in Monaco Editor  
**Delay**: 1 second debounce (prevents excessive API calls)  
**Endpoint**: `POST /agent/validate`

### 2. Validation Flow

```
User types in editor
       ↓
Debounce 1 second
       ↓
Call /agent/validate
       ↓
Python bridge validates with Pydantic
       ↓
Return errors or success
       ↓
Update UI with validation status
```

### 3. UI States

#### Valid Contract ✅
```
🟢 Valid
```
- Green indicator
- No error panel
- User can save

#### Validating ⏳
```
🟡 Validating...
```
- Yellow pulsing indicator
- Shows during API call

#### Invalid Contract ❌
```
🔴 2 errors

❌ metadata.id: Field required
❌ scheduling.schedule: Invalid cron expression
```
- Red indicator
- Error panel with details
- User can still save (with warning)

#### No Content ⚪
```
⚪ No content
```
- Gray indicator
- Empty editor

## Backend Validation

### Python Bridge Endpoint

```python
@app.post("/agent/validate")
async def validate(request: ValidateRequest):
    """Validate contract using Pydantic models."""
    try:
        # Parse YAML/JSON
        data = yaml.safe_load(request.content)
        
        # Validate with Pydantic
        DataContract(**data)
        
        return ValidateResponse(valid=True)
    except ValidationError as e:
        errors = [f"{field}: {msg}" for field, msg in e.errors()]
        return ValidateResponse(valid=False, errors=errors)
```

### Pydantic Models

```python
class DataContract(BaseModel):
    """ODCS DataContract with full validation."""
    metadata: MetadataSection
    scheduling: SchedulingSection
    technical_ingestion: TechnicalIngestionSection
    functional_ingestion: FunctionalIngestionSection
    
    @field_validator('metadata')
    def validate_metadata(cls, v):
        # Custom validation logic
        ...
```

## Error Display

### Error Format

```typescript
interface ValidationError {
  field: string;    // e.g., "metadata.id"
  message: string;  // e.g., "Field required"
}
```

### Error Panel

```tsx
<div className="bg-red-50 border-b border-red-200">
  {validationErrors.map((error) => (
    <div className="flex items-start gap-2">
      <svg className="text-red-500">...</svg>
      <div>
        <span className="font-semibold">{error.field}:</span>
        <span>{error.message}</span>
      </div>
    </div>
  ))}
</div>
```

## Performance Optimization

### 1. Debouncing

```typescript
// Wait 1 second after user stops typing
const timer = setTimeout(validateContent, 1000);
```

**Benefit**: Reduces API calls from ~100/min to ~1/min

### 2. Skip Unchanged Content

```typescript
if (content === lastValidated) {
  return; // Skip validation
}
```

**Benefit**: Avoids redundant validations

### 3. Error Handling

```typescript
try {
  await api.validate(content, format);
} catch (error) {
  // Don't show errors if endpoint fails
  setValidationErrors([]);
}
```

**Benefit**: Graceful degradation if backend is down

## User Experience

### Immediate Feedback

- User sees validation status within 1 second of stopping typing
- Errors are clearly displayed with field names
- Visual indicators (colors, icons) make status obvious

### Non-Blocking

- Validation runs in background
- User can continue editing while validating
- Errors don't prevent saving (just warn)

### Clear Error Messages

```
❌ metadata.id: Field required
❌ scheduling.schedule: Invalid cron expression "* * *"
❌ technical_ingestion.source.type: Must be one of: database, api, file
```

## Testing

### Manual Testing

1. Open editor
2. Type invalid YAML
3. Wait 1 second
4. Verify error panel appears
5. Fix errors
6. Verify green "Valid" indicator

### Automated Testing

```typescript
describe('CodeEditor validation', () => {
  it('validates on content change', async () => {
    render(<CodeEditor />);
    
    // Type content
    fireEvent.change(editor, { target: { value: invalidYaml } });
    
    // Wait for debounce
    await waitFor(() => {
      expect(screen.getByText(/error/i)).toBeInTheDocument();
    }, { timeout: 2000 });
  });
});
```

## Configuration

### Debounce Delay

```typescript
// Current: 1000ms (1 second)
const VALIDATION_DELAY = 1000;

// Can be adjusted based on user feedback:
// - 500ms: Faster feedback, more API calls
// - 2000ms: Fewer API calls, slower feedback
```

### Error Display Limit

```typescript
// Show max 10 errors to avoid overwhelming UI
const MAX_ERRORS_DISPLAYED = 10;
```

## Future Improvements

### 1. Inline Error Markers

Show errors directly in Monaco Editor:

```typescript
monaco.editor.setModelMarkers(model, 'odcs', [
  {
    startLineNumber: 5,
    startColumn: 1,
    endLineNumber: 5,
    endColumn: 20,
    message: 'Field required',
    severity: monaco.MarkerSeverity.Error
  }
]);
```

### 2. Auto-Fix Suggestions

```
❌ metadata.id: Field required
   💡 Suggestion: Add "id: my_contract"
```

### 3. Validation on Save

```typescript
const handleSave = async () => {
  // Validate before saving
  const result = await api.validate(content, format);
  
  if (!result.valid) {
    // Show confirmation dialog
    const confirmed = confirm('Contract has errors. Save anyway?');
    if (!confirmed) return;
  }
  
  // Save
  await api.save(content);
};
```

### 4. Validation History

Track validation results over time:

```typescript
interface ValidationHistory {
  timestamp: Date;
  valid: boolean;
  errorCount: number;
}
```

## Benefits

1. **Immediate Feedback**: Users see errors as they type
2. **Prevents Invalid Contracts**: Catches errors before submission
3. **Better UX**: Clear, actionable error messages
4. **Reduced Support**: Users fix errors themselves
5. **Faster Development**: No need to submit to see errors

## Limitations

1. **Network Dependency**: Requires backend connection
2. **Latency**: 1 second delay before validation
3. **API Load**: Each edit triggers validation call
4. **No Offline Mode**: Can't validate without backend

## Monitoring

### Metrics to Track

- Validation API call frequency
- Average validation time
- Error rate (% of validations that fail)
- Most common validation errors
- User fix rate (errors fixed vs ignored)

### Logging

```typescript
console.log('Validation result:', {
  valid: result.valid,
  errorCount: result.errors?.length || 0,
  duration: Date.now() - startTime
});
```

## Documentation

- **User Guide**: How to interpret validation errors
- **Developer Guide**: How to add new validation rules
- **API Docs**: `/agent/validate` endpoint specification
