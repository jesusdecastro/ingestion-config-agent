# Templates Section - Quick Reference

## API Endpoints

### List Templates
```bash
GET /api/templates?industry=finance&complexity=beginner&search=batch
```

### Get Template Details
```bash
GET /api/templates/{template_id}
```

### List Categories
```bash
GET /api/templates/categories/list
```

### Record Usage
```bash
POST /api/templates/{template_id}/use
```

### Add Rating
```bash
POST /api/templates/{template_id}/rate
Body: {"rating": 4.5}
```

## Frontend Routes

- **Templates Page:** `/templates`
- **Editor:** `/editor` (after using template)

## Template Structure

```json
{
  "id": "industry_usecase_complexity_name",
  "name": "Display Name",
  "description": "Template description",
  "category": {
    "name": "Category Name",
    "industry": "finance|healthcare|retail|...",
    "use_case": "batch_processing|real_time_streaming|...",
    "complexity_level": "beginner|intermediate|advanced",
    "tags": ["tag1", "tag2"]
  },
  "content": {
    // Full ODCS DataContract
  },
  "version": "1.0.0",
  "created_at": "ISO timestamp",
  "created_by": "system|user",
  "is_custom": false,
  "usage_metrics": {
    "usage_count": 0,
    "popularity_score": 0.0,
    "user_ratings": []
  }
}
```

## File Locations

### Backend
- **API:** `apps/api/python_bridge.py`
- **Manager:** `backend/templates/manager.py`
- **Models:** `backend/templates/models.py`
- **Storage:** `backend/storage/template_storage.py`

### Frontend
- **Page:** `apps/web/src/pages/TemplatesPage.tsx`
- **Store:** `apps/web/src/stores/editor.ts`

### Data
- **Templates:** `data/templates/{industry}/{use_case}/{complexity}/{id}.json`
- **Metadata:** `data/templates/metadata.json`
- **Index:** `data/templates/category_index.json`

## Industry Icons

- 🏦 finance
- 🏥 healthcare
- 🛒 retail
- 🏭 manufacturing
- 💻 technology
- 🏛️ government
- 🎓 education
- ⚙️ custom

## Complexity Colors

- **Beginner:** Green (`bg-green-100 text-green-800`)
- **Intermediate:** Yellow (`bg-yellow-100 text-yellow-800`)
- **Advanced:** Red (`bg-red-100 text-red-800`)

## Common Tasks

### Add New Template
1. Create JSON file in appropriate directory
2. Update `metadata.json`
3. Update `category_index.json`
4. Restart Python bridge

### Test Locally
```powershell
.\make.ps1 web-full
# Navigate to http://localhost:5173/templates
```

### Debug API
```powershell
# Check Python bridge logs
# Check browser console
curl http://localhost:8000/api/templates
```

## Key Features

- ✅ Search templates
- ✅ Filter by industry
- ✅ Filter by complexity
- ✅ Preview template content
- ✅ Use template in editor
- ✅ Track usage
- ✅ Rate templates (backend only)

## Status

**Current:** Fully implemented, ready for testing  
**Next:** Add sample templates and manual testing
