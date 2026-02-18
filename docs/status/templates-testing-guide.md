# Templates Section - Testing Guide

## Prerequisites

1. Full stack running: `.\make.ps1 web-full`
2. Python bridge on port 8000
3. React app on port 5173
4. Node API on port 3000

## Quick Test (No Templates)

Since `data/templates/` is currently empty, you'll see an empty state. This is expected.

### Test Empty State

1. Navigate to http://localhost:5173/templates
2. Should see: "Loading templates..." → "Showing 0 of 0 templates"
3. Empty state message: "No templates found"

### Test API Endpoints

```powershell
# List templates (should return empty array)
curl http://localhost:8000/api/templates

# List categories (should return empty array)
curl http://localhost:8000/api/templates/categories/list

# Health check
curl http://localhost:8000/health
```

## Full Test (With Sample Template)

### Create a Sample Template

Create `data/templates/finance/batch_processing/beginner/sample_template.json`:

```json
{
  "id": "finance_batch_processing_beginner_sample",
  "name": "Basic Financial Batch Processing",
  "description": "Simple template for batch processing financial data",
  "category": {
    "name": "Finance",
    "industry": "finance",
    "use_case": "batch_processing",
    "complexity_level": "beginner",
    "tags": ["finance", "batch", "beginner"]
  },
  "content": {
    "dataContractSpecification": "1.0.0",
    "id": "sample-financial-batch",
    "info": {
      "title": "Financial Batch Processing",
      "version": "1.0.0",
      "description": "Sample financial data contract"
    },
    "servers": {
      "production": {
        "type": "s3",
        "location": "s3://my-bucket/financial-data/"
      }
    },
    "models": {
      "transaction": {
        "type": "table",
        "fields": {
          "transaction_id": {
            "type": "string",
            "required": true
          },
          "amount": {
            "type": "number",
            "required": true
          },
          "timestamp": {
            "type": "timestamp",
            "required": true
          }
        }
      }
    }
  },
  "version": "1.0.0",
  "created_at": "2026-01-30T00:00:00",
  "updated_at": null,
  "created_by": "system",
  "is_custom": false,
  "base_template_id": null,
  "usage_metrics": {
    "usage_count": 0,
    "last_used": null,
    "popularity_score": 0.0,
    "user_ratings": []
  }
}
```

### Update Metadata

Update `data/templates/metadata.json`:

```json
{
  "finance_batch_processing_beginner_sample": {
    "id": "finance_batch_processing_beginner_sample",
    "name": "Basic Financial Batch Processing",
    "description": "Simple template for batch processing financial data",
    "category": {
      "name": "Finance",
      "industry": "finance",
      "use_case": "batch_processing",
      "complexity_level": "beginner",
      "tags": ["finance", "batch", "beginner"]
    },
    "version": "1.0.0",
    "created_by": "system",
    "created_at": "2026-01-30T00:00:00",
    "updated_at": null,
    "is_custom": false,
    "base_template_id": null,
    "usage_metrics": {
      "usage_count": 0,
      "last_used": null,
      "popularity_score": 0.0,
      "user_ratings": []
    },
    "file_path": "data/templates/finance/batch_processing/beginner/finance_batch_processing_beginner_sample.json",
    "template_type": "ODCSTemplate"
  }
}
```

### Update Category Index

Update `data/templates/category_index.json`:

```json
{
  "by_industry": {
    "finance": [
      {
        "id": "finance_batch_processing_beginner_sample",
        "name": "Basic Financial Batch Processing",
        "popularity_score": 0.0
      }
    ]
  },
  "by_use_case": {
    "batch_processing": [
      {
        "id": "finance_batch_processing_beginner_sample",
        "name": "Basic Financial Batch Processing",
        "popularity_score": 0.0
      }
    ]
  },
  "by_complexity": {
    "beginner": [
      {
        "id": "finance_batch_processing_beginner_sample",
        "name": "Basic Financial Batch Processing",
        "popularity_score": 0.0
      }
    ]
  },
  "by_tags": {
    "finance": [
      {
        "id": "finance_batch_processing_beginner_sample",
        "name": "Basic Financial Batch Processing",
        "popularity_score": 0.0
      }
    ],
    "batch": [
      {
        "id": "finance_batch_processing_beginner_sample",
        "name": "Basic Financial Batch Processing",
        "popularity_score": 0.0
      }
    ],
    "beginner": [
      {
        "id": "finance_batch_processing_beginner_sample",
        "name": "Basic Financial Batch Processing",
        "popularity_score": 0.0
      }
    ]
  }
}
```

### Restart and Test

1. Restart Python bridge: `.\make.ps1 python-bridge`
2. Navigate to http://localhost:5173/templates
3. Should see 1 template card with 🏦 icon

### Test Functionality

#### Search
- Type "financial" → Should show template
- Type "healthcare" → Should show empty state
- Clear search → Should show template again

#### Filters
- Click "Filters" button
- Select "finance" industry → Should show template
- Select "intermediate" complexity → Should show empty state
- Click "Clear all filters" → Should show template

#### Preview
- Click template card or "Preview" button
- Modal should open showing:
  - Template name and description
  - Industry, use case, complexity badges
  - Full JSON content
  - "Use Template" and "Cancel" buttons

#### Use Template
- In preview modal, click "Use Template"
- Should navigate to `/editor`
- Editor should contain the template JSON
- Check browser console for usage tracking request

### API Testing

```powershell
# List templates
curl http://localhost:8000/api/templates
# Should return array with 1 template

# Get specific template
curl http://localhost:8000/api/templates/finance_batch_processing_beginner_sample
# Should return full template with content

# List categories
curl http://localhost:8000/api/templates/categories/list
# Should return array with 1 category

# Record usage
curl -X POST http://localhost:8000/api/templates/finance_batch_processing_beginner_sample/use
# Should return success message

# Add rating
curl -X POST http://localhost:8000/api/templates/finance_batch_processing_beginner_sample/rate \
  -H "Content-Type: application/json" \
  -d '{"rating": 4.5}'
# Should return success message

# Verify usage was recorded
curl http://localhost:8000/api/templates/finance_batch_processing_beginner_sample
# usage_count should be 1, user_ratings should contain 4.5
```

## Test Checklist

### UI Tests
- [ ] Page loads without errors
- [ ] Templates display in grid
- [ ] Search works
- [ ] Industry filter works
- [ ] Complexity filter works
- [ ] Clear filters works
- [ ] Template card shows correct info
- [ ] Preview modal opens
- [ ] Preview shows full content
- [ ] Use Template loads content in editor
- [ ] Navigation to editor works
- [ ] Responsive layout (mobile/tablet/desktop)

### API Tests
- [ ] GET /api/templates returns templates
- [ ] GET /api/templates/{id} returns details
- [ ] GET /api/templates/categories/list returns categories
- [ ] POST /api/templates/{id}/use records usage
- [ ] POST /api/templates/{id}/rate adds rating
- [ ] Error handling for invalid IDs
- [ ] Error handling for invalid ratings

### Integration Tests
- [ ] Template content loads correctly in editor
- [ ] Usage tracking updates metadata
- [ ] Ratings update average correctly
- [ ] Filters work with multiple templates
- [ ] Search works across all fields

## Common Issues

### Templates Not Showing
- Check `data/templates/metadata.json` exists and is valid JSON
- Check template file exists at path specified in metadata
- Check Python bridge logs for errors
- Restart Python bridge after adding templates

### Preview Not Working
- Check browser console for fetch errors
- Verify template ID matches exactly
- Check Python bridge is running on port 8000

### Use Template Not Loading
- Check editor store is working
- Check navigation is working
- Verify content is valid JSON

## Performance Testing

With 100+ templates:
- Page load should be < 2 seconds
- Search should be instant (client-side)
- Filtering should be instant (client-side)
- Preview should load < 500ms

## Browser Testing

Test in:
- [ ] Chrome/Edge (Chromium)
- [ ] Firefox
- [ ] Safari (if available)

## Accessibility Testing

- [ ] Keyboard navigation works
- [ ] Screen reader announces elements
- [ ] Focus indicators visible
- [ ] Color contrast sufficient

## Conclusion

Once sample templates are created and tests pass, the Templates section is ready for production use.
