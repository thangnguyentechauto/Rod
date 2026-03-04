# Step 4: RBAC Implementation Guide

## Quick Start Guide

### Testing the API with cURL

#### 1. Authentication First

```bash
# Register new user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "editor@example.com",
    "password": "EditorPass123",
    "full_name": "Content Editor"
  }'

# Save the access_token from response
TOKEN="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
```

#### 2. Create a Page (Admin Only)

```bash
# Only admin can create pages
curl -X POST http://localhost:8000/api/pages \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "facebook_page_id": "123456789",
    "name": "My Brand Page",
    "access_token": "FACEBOOK_ACCESS_TOKEN",
    "thumbnail_url": "https://example.com/thumb.jpg",
    "reup_config": {
      "enabled": true,
      "schedule_time": "09:00",
      "append_source_link": true,
      "auto_approve": false,
      "min_engagement_threshold": 100
    }
  }'
```

#### 3. List Pages (Any Authenticated User)

```bash
# List pages with pagination
curl -X GET 'http://localhost:8000/api/pages?page=1&per_page=10' \
  -H "Authorization: Bearer $TOKEN"

# Filter by status
curl -X GET 'http://localhost:8000/api/pages?status=active' \
  -H "Authorization: Bearer $TOKEN"

# Search by name
curl -X GET 'http://localhost:8000/api/pages?search=Brand' \
  -H "Authorization: Bearer $TOKEN"
```

#### 4. Get Page Details

```bash
curl -X GET 'http://localhost:8000/api/pages/{page_id}' \
  -H "Authorization: Bearer $TOKEN"
```

#### 5. Toggle Page Status (Admin Only)

```bash
curl -X PATCH 'http://localhost:8000/api/pages/{page_id}/status' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "status": "inactive"
  }'
```

#### 6. Update Page Configuration (Admin Only)

```bash
curl -X PUT 'http://localhost:8000/api/pages/{page_id}/config' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "enabled": true,
    "schedule_time": "10:00",
    "append_source_link": true,
    "auto_approve": false,
    "min_engagement_threshold": 150
  }'
```

#### 7. List Posts (Viewer+)

```bash
curl -X GET 'http://localhost:8000/api/posts?page=1&per_page=10' \
  -H "Authorization: Bearer $TOKEN"

# Filter by page
curl -X GET 'http://localhost:8000/api/posts?page_id={page_id}' \
  -H "Authorization: Bearer $TOKEN"

# Filter by status
curl -X GET 'http://localhost:8000/api/posts?status=pending' \
  -H "Authorization: Bearer $TOKEN"
```

#### 8. Approve Post (Editor+)

```bash
curl -X PATCH 'http://localhost:8000/api/posts/{post_id}/approve' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "hashtags": ["#marketing", "#socialmedia"],
    "scheduled_at": "2026-03-05T10:00:00Z",
    "append_source": true
  }'
```

#### 9. Reject Post (Editor+)

```bash
curl -X PATCH 'http://localhost:8000/api/posts/{post_id}/reject' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "reason": "Content does not meet quality standards"
  }'
```

#### 10. Update Post Hashtags (Editor+)

```bash
curl -X PATCH 'http://localhost:8000/api/posts/{post_id}/hashtags' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "hashtags": ["#updated", "#tags"]
  }'
```

#### 11. Get Dashboard Summary (Viewer+)

```bash
curl -X GET 'http://localhost:8000/api/dashboard/summary' \
  -H "Authorization: Bearer $TOKEN"
```

#### 12. Get Posts Chart Data (Viewer+)

```bash
curl -X GET 'http://localhost:8000/api/dashboard/chart/posts?period=month' \
  -H "Authorization: Bearer $TOKEN"
```

#### 13. Get Engagement Chart (Viewer+)

```bash
curl -X GET 'http://localhost:8000/api/dashboard/chart/engagement?period=week' \
  -H "Authorization: Bearer $TOKEN"
```

#### 14. Get Top Posts (Viewer+)

```bash
curl -X GET 'http://localhost:8000/api/dashboard/top-posts?period=month&limit=5' \
  -H "Authorization: Bearer $TOKEN"
```

#### 15. List Zalo Conversations (Viewer+)

```bash
curl -X GET 'http://localhost:8000/api/zalo/conversations?page=1&per_page=10' \
  -H "Authorization: Bearer $TOKEN"
```

#### 16. Get Unsummarized Messages (Viewer+)

```bash
curl -X GET 'http://localhost:8000/api/zalo/conversations/{conversation_id}/messages' \
  -H "Authorization: Bearer $TOKEN"
```

#### 17. Trigger Summary (Editor+)

```bash
curl -X POST 'http://localhost:8000/api/zalo/conversations/{conversation_id}/summarize' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "summary_type": "conversation"
  }'
```

#### 18. Get Summary Logs (Viewer+)

```bash
curl -X GET 'http://localhost:8000/api/zalo/summary-logs?page=1&per_page=10' \
  -H "Authorization: Bearer $TOKEN"
```

#### 19. Update Conversation Config (Admin Only)

```bash
curl -X PUT 'http://localhost:8000/api/zalo/conversations/{conversation_id}/config' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "name": "Customer Support",
    "summary_enabled": true,
    "schedule_times": ["09:00", "14:00", "18:00"]
  }'
```

#### 20. Admin: List All Users (Admin Only)

```bash
curl -X GET 'http://localhost:8000/api/admin/users?page=1&per_page=10' \
  -H "Authorization: Bearer $TOKEN"

# Filter by role
curl -X GET 'http://localhost:8000/api/admin/users?role=editor' \
  -H "Authorization: Bearer $TOKEN"

# Filter active only
curl -X GET 'http://localhost:8000/api/admin/users?active_only=true' \
  -H "Authorization: Bearer $TOKEN"

# Search by email or name
curl -X GET 'http://localhost:8000/api/admin/users?search=john@example.com' \
  -H "Authorization: Bearer $TOKEN"
```

#### 21. Admin: Get User Details (Admin Only)

```bash
curl -X GET 'http://localhost:8000/api/admin/users/{user_id}' \
  -H "Authorization: Bearer $TOKEN"
```

#### 22. Admin: Update User Role (Admin Only)

```bash
curl -X PATCH 'http://localhost:8000/api/admin/users/{user_id}/role' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "role": "editor"
  }'
```

#### 23. Admin: Update User Status (Admin Only)

```bash
# Deactivate user
curl -X PATCH 'http://localhost:8000/api/admin/users/{user_id}/status' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "is_active": false
  }'

# Reactivate user
curl -X PATCH 'http://localhost:8000/api/admin/users/{user_id}/status' \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "is_active": true
  }'
```

#### 24. Admin: Delete User (Soft Delete) (Admin Only)

```bash
curl -X DELETE 'http://localhost:8000/api/admin/users/{user_id}' \
  -H "Authorization: Bearer $TOKEN"
```

#### 25. Admin: Get User Statistics (Admin Only)

```bash
curl -X GET 'http://localhost:8000/api/admin/users/stats/overview' \
  -H "Authorization: Bearer $TOKEN"
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid page ID format"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token",
  "headers": {"WWW-Authenticate": "Bearer"}
}
```

### 403 Forbidden
```json
{
  "detail": "Access denied. Required roles: [admin]"
}
```

### 404 Not Found
```json
{
  "detail": "Page not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Error listing pages"
}
```

## Frontend Integration Example

### React TypeScript Component

```typescript
import axios from 'axios';
import { useState, useEffect } from 'react';

interface Page {
  id: string;
  name: string;
  facebook_page_id: string;
  status: string;
  created_at: string;
}

export function PagesComponent() {
  const [pages, setPages] = useState<Page[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  const token = localStorage.getItem('access_token');
  
  const api = axios.create({
    baseURL: 'http://localhost:8000/api',
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json'
    }
  });
  
  useEffect(() => {
    fetchPages();
  }, []);
  
  const fetchPages = async () => {
    setLoading(true);
    try {
      const response = await api.get('/pages?page=1&per_page=10');
      setPages(response.data.pages);
      setError(null);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error loading pages');
    } finally {
      setLoading(false);
    }
  };
  
  const createPage = async (pageData: any) => {
    try {
      const response = await api.post('/pages', pageData);
      setPages([...pages, response.data]);
      return response.data;
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error creating page');
      throw err;
    }
  };
  
  const approvPost = async (postId: string, data: any) => {
    try {
      const response = await api.patch(`/posts/${postId}/approve`, data);
      return response.data;
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error approving post');
      throw err;
    }
  };
  
  return (
    <div>
      {error && <div className="error">{error}</div>}
      {loading && <div>Loading...</div>}
      {pages.map(page => (
        <div key={page.id} className="page-card">
          <h3>{page.name}</h3>
          <p>Status: {page.status}</p>
          <p>ID: {page.facebook_page_id}</p>
        </div>
      ))}
    </div>
  );
}
```

## Testing Checklist

- [ ] Viewer user can list/view pages, posts, dashboard
- [ ] Viewer user cannot create pages (403)
- [ ] Viewer user cannot approve posts (403)
- [ ] Editor user can approve/reject posts
- [ ] Editor user cannot create pages (403)
- [ ] Admin user can create/update pages
- [ ] Admin user can manage users
- [ ] Cannot demote self from admin
- [ ] Cannot deactivate own account
- [ ] Invalid tokens return 401
- [ ] Expired tokens return 401
- [ ] Pagination works correctly
- [ ] Filters return correct results

## Performance Tips

1. **Pagination**: Always paginate list endpoints
   - Default: 10 items per page
   - Max: 100 items per page

2. **Filtering**: Use available filters to reduce results
   - Status filters for posts
   - Role filters for users
   - Search filters for names

3. **Caching**: Cache frequently accessed data
   - Dashboard summary (5 min cache)
   - User list (10 min cache)
   - Page details (10 min cache)

4. **Rate Limiting**: Plan for limits if implemented
   - Login: 5 attempts per minute
   - API: 100 requests per minute

---

**Next Steps**: Implement Step 5 features (email verification, password reset, rate limiting)
