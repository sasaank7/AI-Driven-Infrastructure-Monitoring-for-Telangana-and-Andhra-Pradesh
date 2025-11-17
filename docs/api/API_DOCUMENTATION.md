# AI Infrastructure Monitoring System - API Documentation

## Base URL
```
Production: https://api.infra.telangana.gov.in
Development: http://localhost:8000
```

## Authentication

All API endpoints (except public endpoints) require JWT authentication.

### Obtain Access Token
```http
POST /api/v1/users/token
Content-Type: application/json

{
  "username": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Using Token
Include the token in the Authorization header:
```
Authorization: Bearer <access_token>
```

---

## Pothole Detection API

### 1. Detect Pothole from Image

Upload an image to detect potholes using ML models.

**Endpoint:** `POST /api/v1/potholes/detect`

**Request:**
```http
POST /api/v1/potholes/detect
Content-Type: multipart/form-data
Authorization: Bearer <token>

image: <file>
latitude: 17.385044
longitude: 78.486671
source: "mobile_app"
camera_id: "CAM-123" (optional)
```

**Response:**
```json
{
  "detected": true,
  "pothole_id": 1234,
  "severity": "moderate",
  "estimated_depth": 3.5,
  "estimated_area": 0.45,
  "confidence": 0.87,
  "location": {
    "latitude": 17.385044,
    "longitude": 78.486671,
    "address": "Road No. 36, Jubilee Hills",
    "ward": "Ward-83",
    "zone": "Serilingampally"
  },
  "status": "pending",
  "priority": 2
}
```

**Status Codes:**
- `200 OK` - Pothole detected successfully
- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Authentication required
- `500 Internal Server Error` - Server error

---

### 2. List Potholes

Retrieve list of potholes with filtering options.

**Endpoint:** `GET /api/v1/potholes/list`

**Query Parameters:**
- `skip` (int): Number of records to skip (default: 0)
- `limit` (int): Maximum records to return (default: 100)
- `zone` (string): Filter by GHMC zone
- `ward` (string): Filter by ward
- `status` (enum): Filter by status (pending, in_progress, completed)
- `severity` (enum): Filter by severity (minor, moderate, severe)
- `start_date` (datetime): Filter by detection date (start)
- `end_date` (datetime): Filter by detection date (end)

**Example:**
```http
GET /api/v1/potholes/list?zone=Khairatabad&status=pending&limit=50
Authorization: Bearer <token>
```

**Response:**
```json
{
  "total": 237,
  "skip": 0,
  "limit": 50,
  "data": [
    {
      "id": 1234,
      "latitude": 17.385044,
      "longitude": 78.486671,
      "address": "Road No. 36, Jubilee Hills",
      "ward": "Ward-83",
      "zone": "Serilingampally",
      "severity": "moderate",
      "status": "pending",
      "confidence_score": 0.87,
      "detected_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

---

### 3. Get Pothole Details

Retrieve detailed information about a specific pothole.

**Endpoint:** `GET /api/v1/potholes/{pothole_id}`

**Example:**
```http
GET /api/v1/potholes/1234
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": 1234,
  "latitude": 17.385044,
  "longitude": 78.486671,
  "address": "Road No. 36, Jubilee Hills",
  "ward": "Ward-83",
  "zone": "Serilingampally",
  "severity": "moderate",
  "status": "in_progress",
  "confidence_score": 0.87,
  "detected_at": "2024-01-15T10:30:00Z",
  "estimated_depth": 3.5,
  "estimated_area": 0.45,
  "image_url": "/uploads/potholes/pothole_20240115_103000.jpg",
  "detection_image_url": "/uploads/potholes/pothole_20240115_103000_annotated.jpg",
  "detection_source": "mobile_app",
  "priority": 2,
  "assigned_to": 567,
  "assigned_at": "2024-01-15T11:00:00Z",
  "resolution_notes": null,
  "actual_cost": null
}
```

---

### 4. Assign Pothole to Officer

Assign a pothole repair task to a field officer.

**Endpoint:** `PUT /api/v1/potholes/{pothole_id}/assign`

**Request:**
```http
PUT /api/v1/potholes/1234/assign
Content-Type: application/json
Authorization: Bearer <token>

{
  "officer_id": 567
}
```

**Response:**
```json
{
  "message": "Pothole assigned successfully",
  "pothole_id": 1234,
  "assigned_to": "Rajesh Kumar",
  "status": "in_progress"
}
```

---

### 5. Resolve Pothole

Mark a pothole as resolved with resolution details.

**Endpoint:** `PUT /api/v1/potholes/{pothole_id}/resolve`

**Request:**
```http
PUT /api/v1/potholes/1234/resolve
Content-Type: multipart/form-data
Authorization: Bearer <token>

notes: "Pothole filled with cold mix asphalt"
actual_cost: 5000
resolution_image: <file>
```

**Response:**
```json
{
  "message": "Pothole marked as resolved",
  "pothole_id": 1234,
  "resolved_at": "2024-01-16T14:30:00Z",
  "actual_cost": 5000
}
```

---

### 6. Get Pothole Analytics

Retrieve analytics and statistics for potholes.

**Endpoint:** `GET /api/v1/potholes/analytics/summary`

**Query Parameters:**
- `zone` (string): Filter by zone (optional)
- `days` (int): Number of days to analyze (default: 30)

**Example:**
```http
GET /api/v1/potholes/analytics/summary?zone=Khairatabad&days=30
Authorization: Bearer <token>
```

**Response:**
```json
{
  "period_days": 30,
  "zone": "Khairatabad",
  "total_potholes": 458,
  "status_breakdown": {
    "pending": 123,
    "in_progress": 245,
    "resolved": 90
  },
  "severity_breakdown": {
    "minor": 234,
    "moderate": 178,
    "severe": 46
  },
  "avg_resolution_time_hours": 36.5,
  "resolution_rate": 19.65
}
```

---

## Illegal Construction Detection API

### 1. Detect Buildings from Satellite Image

Analyze satellite imagery to detect buildings.

**Endpoint:** `POST /api/v1/constructions/detect`

**Request:**
```http
POST /api/v1/constructions/detect
Content-Type: multipart/form-data
Authorization: Bearer <token>

satellite_image: <file>
latitude: 17.385044
longitude: 78.486671
survey_number: "123/A"
approved_area: 2000 (optional)
approved_floors: 3 (optional)
```

**Response:**
```json
{
  "success": true,
  "construction_id": 5678,
  "building_count": 1,
  "total_area_sqm": 2450,
  "estimated_height_meters": 12.5,
  "estimated_floors": 4,
  "violation_detected": true,
  "violations": [
    {
      "type": "FLOOR_EXTENSION",
      "description": "Unauthorized floors: 1 extra",
      "severity": "MEDIUM"
    },
    {
      "type": "AREA_VIOLATION",
      "description": "Excess area: 450.00 sqm",
      "severity": "MEDIUM"
    }
  ]
}
```

---

### 2. Change Detection

Compare historical and current satellite images to detect new constructions.

**Endpoint:** `POST /api/v1/constructions/detect-changes`

**Request:**
```http
POST /api/v1/constructions/detect-changes
Content-Type: multipart/form-data
Authorization: Bearer <token>

historical_image: <file>
current_image: <file>
zone: "Kukatpally"
```

**Response:**
```json
{
  "success": true,
  "new_constructions_count": 3,
  "new_buildings": [
    {
      "id": 0,
      "area_pixels": 12450,
      "bbox": [230, 450, 80, 120],
      "center": [270, 510]
    }
  ],
  "total_new_area_sqm": 1245.0,
  "change_detection_path": "/uploads/changes/detection_20240115.jpg"
}
```

---

### 3. List Illegal Constructions

**Endpoint:** `GET /api/v1/constructions/list`

**Query Parameters:**
- `skip`, `limit`, `zone`, `status` (similar to potholes)
- `violation_type` (enum): Filter by violation type

**Response:**
```json
{
  "total": 156,
  "skip": 0,
  "limit": 100,
  "data": [
    {
      "id": 5678,
      "latitude": 17.385044,
      "longitude": 78.486671,
      "address": "Plot No. 456, Miyapur",
      "zone": "Kukatpally",
      "violation_type": "floor_extension",
      "status": "pending",
      "building_footprint_area": 2450,
      "estimated_floors": 4,
      "approved_floors": 3
    }
  ]
}
```

---

## GenAI Chatbot API

### 1. Send Message to Bot

**Endpoint:** `POST /api/v1/genai/chat`

**Request:**
```http
POST /api/v1/genai/chat
Content-Type: application/json

{
  "user_id": "user123",
  "message": "How do I report a pothole?",
  "language": "en"
}
```

**Response:**
```json
{
  "intent": "pothole_report",
  "message": "To report a pothole:\n\n1. Take a clear photo...",
  "actions": [
    {
      "type": "button",
      "label": "Submit Now",
      "action": "open_form"
    }
  ],
  "sources": [],
  "confidence": "high"
}
```

---

### 2. Query Policy Documents

**Endpoint:** `POST /api/v1/genai/query`

**Request:**
```http
POST /api/v1/genai/query
Content-Type: application/json
Authorization: Bearer <token>

{
  "question": "What are the building permission requirements in GHMC?",
  "language": "en"
}
```

**Response:**
```json
{
  "answer": "According to GHMC building permission rules...",
  "sources": [
    {
      "content": "Building Permission Rules - GHMC...",
      "metadata": {
        "source": "ghmc_building_rules.pdf",
        "page": 12
      }
    }
  ],
  "confidence": "high"
}
```

---

## Dashboard & Reports API

### 1. Get Dashboard Summary

**Endpoint:** `GET /api/v1/dashboard/summary`

**Response:**
```json
{
  "period": "last_30_days",
  "potholes": {
    "total": 1245,
    "pending": 456,
    "in_progress": 589,
    "resolved": 200,
    "resolution_rate": 16.1
  },
  "constructions": {
    "total": 234,
    "violations_detected": 178,
    "inspections_completed": 145
  },
  "top_zones": [
    {
      "zone": "Khairatabad",
      "pothole_count": 234,
      "construction_violations": 45
    }
  ]
}
```

---

### 2. Generate Report

**Endpoint:** `POST /api/v1/reports/generate`

**Request:**
```http
POST /api/v1/reports/generate
Content-Type: application/json
Authorization: Bearer <token>

{
  "report_type": "weekly",
  "zone": "Khairatabad",
  "start_date": "2024-01-01",
  "end_date": "2024-01-07"
}
```

**Response:**
```json
{
  "report_id": 9876,
  "report_type": "weekly",
  "zone": "Khairatabad",
  "statistics": {
    "total_potholes": 89,
    "potholes_resolved": 34,
    "total_violations": 12,
    "violations_resolved": 5
  },
  "pdf_url": "/reports/weekly_khairatabad_20240107.pdf",
  "generated_at": "2024-01-07T18:00:00Z"
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message describing what went wrong",
  "error_code": "ERROR_CODE",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common Error Codes

| Code | Status | Description |
|------|--------|-------------|
| `INVALID_INPUT` | 400 | Invalid request parameters |
| `UNAUTHORIZED` | 401 | Authentication required |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `VALIDATION_ERROR` | 422 | Request validation failed |
| `SERVER_ERROR` | 500 | Internal server error |

---

## Rate Limiting

- **Free tier**: 100 requests/hour
- **Government officials**: 1000 requests/hour
- **System integration**: 10,000 requests/hour

Rate limit headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 987
X-RateLimit-Reset: 1642252800
```

---

## Webhooks

Subscribe to events for real-time notifications.

### Available Events
- `pothole.detected`
- `pothole.assigned`
- `pothole.resolved`
- `construction.violation_detected`
- `construction.inspection_completed`

### Webhook Payload Example
```json
{
  "event": "pothole.detected",
  "timestamp": "2024-01-15T10:30:00Z",
  "data": {
    "pothole_id": 1234,
    "severity": "severe",
    "zone": "Khairatabad",
    "location": {
      "latitude": 17.385044,
      "longitude": 78.486671
    }
  }
}
```

---

## SDK Support

Official SDKs available:
- Python: `pip install infra-monitoring-sdk`
- JavaScript/Node.js: `npm install infra-monitoring-sdk`
- Mobile: Android (Java/Kotlin), iOS (Swift)

---

## Support

- **API Status**: https://status.infra.telangana.gov.in
- **Documentation**: https://docs.infra.telangana.gov.in
- **Support Email**: api-support@telangana.gov.in
- **Developer Forum**: https://forum.infra.telangana.gov.in

---

**Version**: 1.0.0
**Last Updated**: January 2024
