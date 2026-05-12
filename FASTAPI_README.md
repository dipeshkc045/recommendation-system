# 🚀 FastAPI Recommendation Engine with Swagger UI

Complete REST API for product recommendations with **interactive Swagger UI documentation**.

---

## ⚡ Quick Start (3 minutes)

### Step 1: Install Dependencies
```bash
cd /home/dipesh/IdeaProjects/personal/recommendation\ engine/recommenders
source .venv/bin/activate
pip install -r requirements_api.txt
```

### Step 2: Run the Server
```bash
python recommendation_api.py
```

You'll see:
```
🚀 Starting Recommendation API Server
====================================
📍 Swagger UI: http://localhost:8000/docs
📍 ReDoc UI: http://localhost:8000/redoc
📍 OpenAPI JSON: http://localhost:8000/openapi.json
====================================
```

### Step 3: Open Browser
Visit: **http://localhost:8000/docs** 🎉

---

## 📖 What You'll See in Swagger UI

### ✅ Interactive Endpoints
- Click any endpoint to expand
- See request/response schemas
- Try it out button
- Test directly in browser
- See live responses

### ✅ Full Documentation
- All parameters explained
- Data types shown
- Example values provided
- Error codes documented

### ✅ OpenAPI Spec
- Download JSON schema
- Import into Postman/IntelliJ
- Generate client code

---

## 🔌 API Endpoints Overview

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Check if service is running |
| `/recommend` | POST | Get recommendations for 1 customer |
| `/customer/{id}` | GET | Quick path-based recommendation |
| `/recommend-bulk` | POST | Get recommendations for multiple customers |
| `/model-info` | GET | See model details |
| `/docs` | GET | Swagger UI (Interactive!) |
| `/redoc` | GET | ReDoc UI (Alternative docs) |

---

## 💻 Example: Get Recommendations

### In Swagger UI (Easiest)
1. Go to http://localhost:8000/docs
2. Click on **POST /recommend**
3. Click **Try it out**
4. Change customer_id if you want
5. Click **Execute**
6. See response!

### Using cURL
```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1001,
    "top_k": 5,
    "remove_seen": true
  }'
```

### Using Python
```python
import requests

response = requests.post('http://localhost:8000/recommend', json={
    'customer_id': 1001,
    'top_k': 5,
    'remove_seen': True
})

print(response.json())
```

### Using Java
```java
// See API_GUIDE.md for complete Java examples
```

---

## 📊 Response Example

```json
{
  "customer_id": 1001,
  "recommendations": [
    {
      "product_id": "P-5026",
      "score": 0.95,
      "rank": 1
    },
    {
      "product_id": "P-5031",
      "score": 0.87,
      "rank": 2
    },
    {
      "product_id": "P-5025",
      "score": 0.78,
      "rank": 3
    }
  ],
  "timestamp": "2024-01-20T10:30:00"
}
```

---

## 🧪 Test All Endpoints

Run the test script:
```bash
python test_api.py
```

Output:
```
🧪 RECOMMENDATION API TEST SUITE

✅ Connected to API server!

============================================================
🏥 Testing Health Check
============================================================
Status Code: 200
Response: {...}
✅ Health check passed!

... (more tests) ...

✅ ALL TESTS PASSED!
```

---

## 📮 Using Postman

### Option 1: Import Collection
1. Open Postman
2. Click **Import**
3. Select `Recommendation_API.postman_collection.json`
4. All endpoints ready to test!

### Option 2: OpenAPI Import
1. Open Postman
2. Click **Import** → **Link**
3. Enter: `http://localhost:8000/openapi.json`
4. Auto-generates all requests!

---

## 🐳 Docker Deployment

### Build & Run
```bash
# Build image
docker build -t recommendation-api .

# Run container
docker run -p 8000:8000 recommendation-api
```

### Using Docker Compose
```bash
docker-compose up
```

Then visit: http://localhost:8000/docs

---

## 📝 Files Included

| File | Purpose |
|------|---------|
| `recommendation_api.py` | Main FastAPI application |
| `requirements_api.txt` | Python dependencies |
| `start_api.sh` | Startup script |
| `test_api.py` | Automated tests |
| `API_GUIDE.md` | Detailed API documentation |
| `Dockerfile` | Container image definition |
| `docker-compose.yml` | Multi-container setup |
| `Recommendation_API.postman_collection.json` | Postman collection |

---

## 🔌 Connecting from Java

See **API_GUIDE.md** for complete examples with:
- HttpClient
- OkHttp
- RestTemplate (Spring Boot)
- Error handling

Quick example:
```java
import okhttp3.*;
import org.json.JSONObject;

OkHttpClient client = new OkHttpClient();
JSONObject json = new JSONObject();
json.put("customer_id", 1001);
json.put("top_k", 5);

RequestBody body = RequestBody.create(
    json.toString(),
    MediaType.get("application/json")
);

Request request = new Request.Builder()
    .url("http://localhost:8000/recommend")
    .post(body)
    .build();

Response response = client.newCall(request).execute();
System.out.println(response.body().string());
```

---

## ⚙️ Configuration

Edit `recommendation_api.py`:

```python
# Change port
uvicorn.run(app, port=9000)

# Use different data
df = pd.read_csv('your_data.csv')

# Adjust algorithm
model = SARSingleNode(
    similarity_type="jaccard",
    timedecay_formula="log"
)
```

---

## 🚨 Troubleshooting

### Port 8000 already in use
```bash
# Find what's using it
lsof -i :8000

# Kill it
kill -9 <PID>

# Or use different port
uvicorn recommendation_api:app --port 8001
```

### Dependencies not installing
```bash
# Upgrade pip
pip install --upgrade pip

# Try again
pip install -r requirements_api.txt
```

### Can't connect to localhost:8000
```bash
# Make sure server is running
# Check if port is actually listening
netstat -an | grep 8000

# Try with 127.0.0.1 instead of localhost
```

---

## 📈 Performance Tips

1. **Test in Swagger UI first** - See response time
2. **Use bulk endpoint** - More efficient for multiple customers
3. **Generate nightly** - Pre-compute all recommendations
4. **Cache results** - Store in database/Redis
5. **Use Docker** - Better resource isolation

---

## 🎯 Next Steps

1. ✅ Start the server: `python recommendation_api.py`
2. ✅ Visit Swagger UI: http://localhost:8000/docs
3. ✅ Try a request in the UI
4. ✅ Integrate with your Java app
5. ✅ Deploy with Docker

---

## 📚 Documentation Files

- **API_GUIDE.md** - Comprehensive API reference
- **README.md** - Project overview
- **ECOMMERCE_GUIDE.md** - E-commerce specific guide
- **QUICK_START.md** - General quick start

---

## 🤝 Support

- **Swagger UI Error Codes** - Expand each endpoint to see error responses
- **Logs** - Check terminal output for debugging
- **Model Info** - `curl http://localhost:8000/model-info`
- **Health Check** - `curl http://localhost:8000/health`

---

**Ready to use! 🎉**

Go to: **http://localhost:8000/docs**
