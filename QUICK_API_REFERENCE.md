# ⚡ FastAPI Quick Reference

## 🚀 Start Server (One Command)
```bash
python recommendation_api.py
```

## 🌐 URLs
- **Swagger UI**: http://localhost:8000/docs ← **Try here first!**
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json
- **Health**: http://localhost:8000/health

---

## 📡 API Endpoints

### 1️⃣ Get Recommendations (POST)
```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1001,
    "top_k": 5,
    "remove_seen": true
  }'
```

**Response:**
```json
{
  "customer_id": 1001,
  "recommendations": [
    {"product_id": "P-5026", "score": 0.95, "rank": 1},
    {"product_id": "P-5031", "score": 0.87, "rank": 2}
  ]
}
```

---

### 2️⃣ Quick Path (GET)
```bash
curl http://localhost:8000/customer/1001?top_k=5
```

---

### 3️⃣ Bulk Recommendations (POST)
```bash
curl -X POST http://localhost:8000/recommend-bulk \
  -H "Content-Type: application/json" \
  -d '{
    "customer_ids": [1001, 1002, 1003],
    "top_k": 5
  }'
```

---

### 4️⃣ Health Check (GET)
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "total_customers": 1050,
  "total_products": 500
}
```

---

### 5️⃣ Model Info (GET)
```bash
curl http://localhost:8000/model-info
```

---

## 🐍 Python Client
```python
import requests

# Single recommendation
response = requests.post('http://localhost:8000/recommend', json={
    'customer_id': 1001,
    'top_k': 5
})
print(response.json())

# Bulk
response = requests.post('http://localhost:8000/recommend-bulk', json={
    'customer_ids': [1001, 1002, 1003],
    'top_k': 5
})
print(response.json())
```

---

## ☕ Java Client (Quick)
```java
import okhttp3.*;
import org.json.*;

OkHttpClient client = new OkHttpClient();

JSONObject json = new JSONObject();
json.put("customer_id", 1001);
json.put("top_k", 5);

RequestBody body = RequestBody.create(json.toString(),
    MediaType.get("application/json"));

Request request = new Request.Builder()
    .url("http://localhost:8000/recommend")
    .post(body)
    .build();

try (Response response = client.newCall(request).execute()) {
    System.out.println(response.body().string());
}
```

---

## 📊 Request/Response Parameters

### Request (Recommend)
| Field | Type | Required | Example |
|-------|------|----------|---------|
| customer_id | int | ✅ | 1001 |
| top_k | int | ❌ | 5 (default) |
| remove_seen | bool | ❌ | true (default) |

### Response
| Field | Type | Description |
|-------|------|-------------|
| customer_id | int | The customer ID requested |
| recommendations | array | List of products |
| product_id | string | Product identifier |
| score | float | Recommendation score (0-1) |
| rank | int | Position in recommendations |
| timestamp | string | When response was generated |

---

## 🧪 Test Everything
```bash
python test_api.py
```

---

## 🐳 Docker
```bash
# Build
docker build -t recommendation-api .

# Run
docker run -p 8000:8000 recommendation-api

# Or Compose
docker-compose up
```

---

## 🔧 Troubleshoot

| Problem | Solution |
|---------|----------|
| Port 8000 in use | `python recommendation_api.py --port 8001` |
| Module not found | `pip install -r requirements_api.txt` |
| Can't access docs | Make sure server is running |
| Connection refused | Server not started or port wrong |

---

## 📦 For Postman Users

1. Click **Import**
2. Choose `Recommendation_API.postman_collection.json`
3. All endpoints ready!

---

## 🎓 Learning Path

1. **Start**: Open http://localhost:8000/docs in browser
2. **Explore**: Try each endpoint in Swagger UI
3. **Test**: Run `python test_api.py`
4. **Integrate**: Use Java client code
5. **Deploy**: Use Docker

---

## 💡 Pro Tips

- **Swagger UI** is interactive - try endpoints directly
- **ReDoc** is for reading documentation
- **OpenAPI JSON** can be imported into other tools
- **Bulk endpoint** is more efficient
- **Health check** to verify server is running

---

**Everything you need in one place!** 🎉
