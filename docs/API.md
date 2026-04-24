# RoboForensics API Documentation

Base URL: `http://localhost:8000`

## Authentication

Currently no authentication required for demo. In production, use API keys:

```bash
curl -H "Authorization: Bearer YOUR_API_KEY" http://localhost:8000/
```

## Endpoints

### Health Check

Check API health and model status.

**GET /** 

**Response:**
```json
{
  "status": "healthy",
  "service": "RoboForensics Inference API",
  "model_loaded": true,
  "database_size": 1523
}
```

---

### Analyze Incident

Analyze a new incident: compute embedding, detect anomalies, find similar patterns.

**POST /analyze**

**Request Body:**
```json
{
  "sensor_data": [
    [0.5, 0.3, 0.1, ...],  // 64 values per timestep
    [0.52, 0.31, 0.09, ...],
    ...  // variable length, will be padded/truncated to 512
  ],
  "event_type": 0,  // 0-9, see Event Types below
  "robot_id": "ROBOT-42",
  "timestamp": "2024-03-15T14:30:00Z",
  "metadata": {
    "location": "Warehouse-A",
    "software_version": "v1.2.3"
  }
}
```

**Response:**
```json
{
  "incident_id": "INC-20240315143000",
  "embedding": [0.023, -0.145, 0.891, ...],  // 128 values
  "anomaly_score": 0.87,
  "similar_incidents": [
    {
      "incident_id": "INC-20240310120000",
      "similarity_score": 0.92,
      "event_type": 0,
      "robot_id": "ROBOT-41",
      "timestamp": "2024-03-10T12:00:00Z",
      "anomaly_score": 0.85,
      "metadata": {...}
    }
  ],
  "analysis": {
    "is_anomaly": true,
    "anomaly_confidence": 0.87,
    "num_similar_incidents": 5,
    "most_similar_score": 0.92,
    "recommendation": "Investigate immediately"
  }
}
```

**Status Codes:**
- `200` - Success
- `422` - Validation error (invalid input)
- `500` - Server error

---

### Search Similar Incidents

Search for incidents similar to a given incident ID.

**POST /search**

**Request Body:**
```json
{
  "query_incident_id": "INC-20240315143000",
  "top_k": 10,
  "similarity_threshold": 0.5
}
```

**Response:**
```json
[
  {
    "incident_id": "INC-20240310120000",
    "similarity_score": 0.92,
    "event_type": 0,
    "robot_id": "ROBOT-41",
    "timestamp": "2024-03-10T12:00:00Z",
    "anomaly_score": 0.85,
    "metadata": {...}
  },
  ...
]
```

**Status Codes:**
- `200` - Success
- `404` - Incident not found
- `500` - Server error

---

### Database Statistics

Get fleet-wide incident statistics.

**GET /database/stats**

**Response:**
```json
{
  "total_incidents": 1523,
  "event_type_distribution": {
    "0": 432,
    "1": 289,
    "2": 156,
    ...
  },
  "anomaly_rate": 0.32,
  "robots_monitored": 50
}
```

---

### WebSocket Real-time Updates

Connect to WebSocket for real-time incident notifications.

**WS /ws**

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
  console.log('Connected');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};
```

**Message Types:**

**Initial Stats (sent on connect):**
```json
{
  "type": "initial_stats",
  "data": {
    "total_incidents": 1523,
    "anomaly_rate": 0.32,
    ...
  }
}
```

**New Incident:**
```json
{
  "type": "new_incident",
  "incident_id": "INC-20240315143000",
  "anomaly_score": 0.87,
  "timestamp": "2024-03-15T14:30:00Z"
}
```

**Client → Server Messages:**

**Ping:**
```json
{
  "type": "ping"
}
```

**Subscribe to filters:**
```json
{
  "type": "subscribe",
  "filters": {
    "robot_id": "ROBOT-42",
    "event_type": 0
  }
}
```

---

## Data Models

### Event Types

| ID | Name | Description |
|----|------|-------------|
| 0 | Collision | Physical collision detected |
| 1 | Software Error | Software exception or crash |
| 2 | Hardware Failure | Motor or component failure |
| 3 | Network Timeout | Communication loss |
| 4 | Battery Critical | Battery voltage too low |
| 5 | Motor Overheating | Motor temperature exceeded |
| 6 | Sensor Malfunction | Sensor reporting invalid data |
| 7 | Navigation Failure | Path planning failure |
| 8 | Payload Drop | Unexpected payload release |
| 9 | Emergency Stop | E-stop triggered |

### Sensor Data Format

Each incident contains time series sensor data: array of arrays, where each inner array is 64-dimensional.

**Sensor indices:**
- `[0:3]` - Velocity (x, y, z) in m/s
- `[3:6]` - Acceleration (x, y, z) in m/s²
- `[6:10]` - Motor currents (4 motors) in A
- `[10:15]` - Temperatures (4 motors + battery) in °C
- `[15]` - Battery voltage in V
- `[16:22]` - IMU (gyro xyz + accel xyz) in rad/s, m/s²
- `[22:30]` - Distance sensors (8 directions) in m
- `[30:64]` - Additional robot-specific sensors

**Sequence length:**
- Variable length input (typically 100-500 timesteps)
- Automatically padded or truncated to 512
- Masking applied to ignore padded values

---

## Error Handling

All errors return JSON with structure:

```json
{
  "detail": "Error message"
}
```

**Common Errors:**

| Status | Error | Solution |
|--------|-------|----------|
| 422 | Validation Error | Check request body format |
| 404 | Not Found | Incident ID doesn't exist |
| 500 | Internal Error | Check server logs |

---

## Rate Limiting

**Current limits:**
- No rate limiting in demo mode

**Production limits (recommended):**
- 100 requests/minute per IP
- 1000 requests/hour per API key
- 10 concurrent WebSocket connections per client

---

## Examples

### cURL

```bash
# Analyze incident
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "sensor_data": [[...], [...]],
    "event_type": 0,
    "robot_id": "ROBOT-42"
  }'

# Search similar
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{
    "query_incident_id": "INC-000123",
    "top_k": 10
  }'

# Get stats
curl http://localhost:8000/database/stats
```

### Python

```python
import requests

# Analyze incident
response = requests.post('http://localhost:8000/analyze', json={
    'sensor_data': [[...], [...]],
    'event_type': 0,
    'robot_id': 'ROBOT-42'
})
result = response.json()
print(f"Anomaly score: {result['anomaly_score']}")

# Search similar
response = requests.post('http://localhost:8000/search', json={
    'query_incident_id': 'INC-000123',
    'top_k': 10
})
similar = response.json()
```

### JavaScript/TypeScript

```typescript
// Analyze incident
const response = await fetch('http://localhost:8000/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    sensor_data: [[...], [...]],
    event_type: 0,
    robot_id: 'ROBOT-42'
  })
});
const result = await response.json();

// WebSocket
const ws = new WebSocket('ws://localhost:8000/ws');
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'new_incident') {
    console.log('New incident:', data.incident_id);
  }
};
```

---

## Best Practices

1. **Batch Processing**: For bulk analysis, process in batches of 10-20 incidents
2. **WebSocket**: Use WebSocket for monitoring, REST API for queries
3. **Caching**: Cache similar incident results for frequently queried incidents
4. **Error Handling**: Implement exponential backoff for retries
5. **Monitoring**: Track API response times and error rates
6. **Validation**: Always validate sensor data before sending

---

## Performance

| Operation | Latency | Throughput |
|-----------|---------|------------|
| Analyze (GPU) | ~10ms | 100 req/s |
| Analyze (CPU) | ~50ms | 20 req/s |
| Search | ~5ms | 200 req/s |
| Stats | ~1ms | 500 req/s |
| WebSocket | ~1ms | N/A |
