# 🛍️ FastAPI Recommendation Engine

Complete REST API for product recommendations with automatic Swagger UI documentation.

---

## 🚀 Quick Start (30 seconds)

### Step 1: Install Dependencies
```bash
cd "/home/dipesh/IdeaProjects/personal/recommendation engine/recommenders"
source .venv/bin/activate
pip install -r requirements_api.txt
```

### Step 2: Run the Server
```bash
python recommendation_api.py
```

Or use the startup script:
```bash
bash start_api.sh
```

### Step 3: Open Swagger UI
Visit: **http://localhost:8000/docs**

You'll see the interactive API documentation where you can test endpoints directly!

---

## 📚 API Endpoints

### 1. **Health Check**
```
GET /health
```
Verify the service is running and model is loaded.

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

### 2. **Get Recommendations** (Main Endpoint)
```
POST /recommend
```

**Request Body:**
```json
{
  "customer_id": 1001,
  "top_k": 5,
  "remove_seen": true
}
```

**Response:**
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

### 3. **Get Recommendations (Quick Path)**
```
GET /customer/{customer_id}?top_k=5
```

Example:
```
GET /customer/1001?top_k=5
```

---

### 4. **Bulk Recommendations**
```
POST /recommend-bulk
```

Get recommendations for multiple customers at once.

**Request Body:**
```json
{
  "customer_ids": [1001, 1002, 1003],
  "top_k": 5
}
```

**Response:**
```json
{
  "recommendations": [
    {
      "customer_id": 1001,
      "recommendations": [...]
    },
    {
      "customer_id": 1002,
      "recommendations": [...]
    }
  ],
  "total_recommendations": 15
}
```

---

### 5. **Model Information**
```
GET /model-info
```

Get details about the trained model.

---

## 🔗 Java Integration Examples

### Java Client with HttpClient
```java
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

public class RecommendationClient {
    private static final String API_URL = "http://localhost:8000";
    private static final HttpClient client = HttpClient.newHttpClient();
    
    public static void main(String[] args) throws Exception {
        // Get recommendations for customer 1001
        getRecommendations(1001, 5);
    }
    
    public static void getRecommendations(int customerId, int topK) throws Exception {
        // Create request body
        JsonObject body = new JsonObject();
        body.addProperty("customer_id", customerId);
        body.addProperty("top_k", topK);
        body.addProperty("remove_seen", true);
        
        // Create HTTP request
        HttpRequest request = HttpRequest.newBuilder()
            .uri(new URI(API_URL + "/recommend"))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString(body.toString()))
            .build();
        
        // Send request
        HttpResponse<String> response = client.send(request, 
            HttpResponse.BodyHandlers.ofString());
        
        // Parse response
        JsonObject result = JsonParser.parseString(response.body()).getAsJsonObject();
        
        System.out.println("Customer: " + result.get("customer_id"));
        System.out.println("Recommendations:");
        
        result.getAsJsonArray("recommendations").forEach(rec -> {
            JsonObject item = rec.getAsJsonObject();
            System.out.println("  - " + item.get("product_id") + 
                             " (Score: " + item.get("score") + ")");
        });
    }
}
```

### Using OkHttp (simpler)
```java
import okhttp3.*;
import org.json.JSONObject;
import org.json.JSONArray;

public class RecommendationService {
    private static final OkHttpClient httpClient = new OkHttpClient();
    private static final String API_URL = "http://localhost:8000";
    
    public JSONArray getRecommendations(int customerId, int topK) throws Exception {
        JSONObject requestBody = new JSONObject();
        requestBody.put("customer_id", customerId);
        requestBody.put("top_k", topK);
        requestBody.put("remove_seen", true);
        
        RequestBody body = RequestBody.create(
            requestBody.toString(),
            MediaType.get("application/json")
        );
        
        Request request = new Request.Builder()
            .url(API_URL + "/recommend")
            .post(body)
            .build();
        
        try (Response response = httpClient.newCall(request).execute()) {
            JSONObject result = new JSONObject(response.body().string());
            return result.getJSONArray("recommendations");
        }
    }
}
```

### Using RestTemplate (Spring Boot)
```java
import org.springframework.web.client.RestTemplate;
import org.springframework.http.ResponseEntity;

@Service
public class RecommendationService {
    private RestTemplate restTemplate = new RestTemplate();
    private static final String API_URL = "http://localhost:8000";
    
    public List<String> getProductRecommendations(int customerId) {
        String url = API_URL + "/customer/" + customerId + "?top_k=5";
        
        ResponseEntity<RecommendationResponse> response = 
            restTemplate.getForEntity(url, RecommendationResponse.class);
        
        return response.getBody()
            .getRecommendations()
            .stream()
            .map(ProductRecommendation::getProductId)
            .collect(Collectors.toList());
    }
}
```

---

## 🎯 Swagger UI Features

When you visit **http://localhost:8000/docs**, you get:

✅ **Interactive Testing** - Try endpoints directly in the browser
✅ **Request/Response Examples** - See what to send and what to expect
✅ **Auto-generated Documentation** - All parameters explained
✅ **Schema Validation** - Ensures correct data types
✅ **Download Spec** - Get OpenAPI JSON for other tools

---

## 🐳 Docker Deployment

### Create `Dockerfile`
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements_api.txt .
RUN pip install --no-cache-dir -r requirements_api.txt

COPY recommendation_api.py .
COPY products_data.csv .

EXPOSE 8000

CMD ["uvicorn", "recommendation_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Run
```bash
# Build image
docker build -t recommendation-api .

# Run container
docker run -p 8000:8000 recommendation-api

# Or with Docker Compose
docker-compose up
```

---

## 📊 Test Endpoints with cURL

### Health Check
```bash
curl http://localhost:8000/health
```

### Get Recommendations
```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1001,
    "top_k": 5,
    "remove_seen": true
  }'
```

### Bulk Recommendations
```bash
curl -X POST http://localhost:8000/recommend-bulk \
  -H "Content-Type: application/json" \
  -d '{
    "customer_ids": [1001, 1002, 1003],
    "top_k": 5
  }'
```

### Model Info
```bash
curl http://localhost:8000/model-info
```

---

## 🔍 Swagger/OpenAPI Files

- **Interactive Swagger UI**: http://localhost:8000/docs
- **ReDoc UI**: http://localhost:8000/redoc
- **OpenAPI JSON Schema**: http://localhost:8000/openapi.json

The OpenAPI JSON can be imported into Postman, IntelliJ, VS Code, etc. for client generation.

---

## ⚙️ Configuration

Edit `recommendation_api.py` to customize:

```python
# Change port
uvicorn.run(app, host="0.0.0.0", port=9000)

# Change data file
df = pd.read_csv('your_data.csv')

# Change algorithm parameters
model = SARSingleNode(
    similarity_type="cosine",  # or "jaccard", "lift"
    timedecay_formula="linear"  # or "log", "exponential"
)
```

---

## 🚨 Troubleshooting

### Port 8000 already in use
```bash
# Use different port
uvicorn recommendation_api:app --port 8001
```

### Model training fails
Make sure your data has columns: `customer_id`, `product_id`, `rating`, `timestamp`

### CORS errors in browser
The API already has CORS enabled for all origins in the code.

---

## 📈 Performance Tips

1. **Cache recommendations** - Generate nightly for all customers
2. **Use bulk endpoint** - More efficient than individual requests
3. **Increase top_k** - Cache more recommendations per customer
4. **Use Docker** - Better isolation and scaling

---

## 📚 Next Steps

1. Visit **http://localhost:8000/docs** and try endpoints
2. Integrate Java client into your e-commerce app
3. Deploy with Docker for production
4. Set up cron jobs to regenerate recommendations daily

Happy recommending! 🎉
