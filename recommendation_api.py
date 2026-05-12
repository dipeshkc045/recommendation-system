"""
FastAPI Recommendation Engine Server
=====================================
REST API server for product recommendations with automatic Swagger UI documentation.

Run with:
    uvicorn recommendation_api:app --reload --host 0.0.0.0 --port 8000

Then visit:
    http://localhost:8000/docs (Swagger UI)
    http://localhost:8000/redoc (ReDoc UI)
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

# Import recommenders
from recommenders.models.sar.sar_singlenode import SARSingleNode
from recommenders.evaluation.python_evaluation import (
    precision_at_k,
    recall_at_k,
    ndcg_at_k
)

# ============================================================
# LOGGING SETUP
# ============================================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================
# FASTAPI APP INITIALIZATION
# ============================================================
app = FastAPI(
    title="Product Recommendation Engine",
    description="🛍️ AI-powered product recommendations for e-commerce",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Enable CORS (so Java can call this from anywhere)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# PYDANTIC MODELS (Request/Response)
# ============================================================

class RecommendationRequest(BaseModel):
    """Request model for getting recommendations"""
    customer_id: int = Field(..., description="Unique customer ID", example=1001)
    top_k: int = Field(5, ge=1, le=100, description="Number of recommendations (1-100)", example=5)
    remove_seen: bool = Field(True, description="Exclude items customer already viewed/bought", example=True)
    
    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": 1001,
                "top_k": 5,
                "remove_seen": True
            }
        }


class ProductRecommendation(BaseModel):
    """Single product recommendation"""
    product_id: str = Field(..., description="Product ID", example="P-5026")
    score: float = Field(..., ge=0, le=1, description="Recommendation score (0-1)", example=0.95)
    rank: int = Field(..., ge=1, description="Recommendation rank", example=1)


class RecommendationResponse(BaseModel):
    """Response model for recommendations"""
    customer_id: int = Field(..., description="Customer ID", example=1001)
    recommendations: List[ProductRecommendation] = Field(..., description="List of recommended products")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": 1001,
                "recommendations": [
                    {"product_id": "P-5026", "score": 0.95, "rank": 1},
                    {"product_id": "P-5031", "score": 0.87, "rank": 2},
                    {"product_id": "P-5025", "score": 0.78, "rank": 3}
                ],
                "timestamp": "2024-01-20T10:30:00"
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status", example="healthy")
    model_loaded: bool = Field(..., description="Whether recommendation model is loaded", example=True)
    total_customers: int = Field(..., description="Total customers in dataset", example=1050)
    total_products: int = Field(..., description="Total products in dataset", example=500)


class BulkRecommendationRequest(BaseModel):
    """Request for bulk recommendations"""
    customer_ids: List[int] = Field(..., description="List of customer IDs", example=[1001, 1002, 1003])
    top_k: int = Field(5, ge=1, le=100, description="Number of recommendations per customer")


class BulkRecommendationResponse(BaseModel):
    """Response for bulk recommendations"""
    recommendations: List[RecommendationResponse] = Field(..., description="Recommendations for each customer")
    total_recommendations: int = Field(..., description="Total recommendations generated")


# ============================================================
# SAMPLE DATA GENERATION
# ============================================================

def create_sample_ecommerce_data(n_customers=100, n_products=50, n_transactions=500):
    """Create sample ecommerce transaction data for demo"""
    logger.info("Creating sample ecommerce data...")
    np.random.seed(42)
    
    data = {
        'customer_id': np.random.randint(1000, 1000 + n_customers, n_transactions),
        'product_id': np.random.randint(5000, 5000 + n_products, n_transactions),
        'rating': np.random.choice([1, 2, 3, 4, 5], n_transactions, p=[0.1, 0.1, 0.2, 0.3, 0.3]),
        'purchase_date': [datetime.now() - timedelta(days=np.random.randint(0, 365)) 
                         for _ in range(n_transactions)]
    }
    
    df = pd.DataFrame(data)
    df = df.drop_duplicates(subset=['customer_id', 'product_id'], keep='first')
    df['timestamp'] = df['purchase_date'].astype(int) // 10**9
    df['product_id'] = 'P-' + df['product_id'].astype(str)
    
    logger.info(f"✅ Created {len(df)} sample transactions")
    return df[['customer_id', 'product_id', 'rating', 'timestamp']]


# ============================================================
# MODEL INITIALIZATION
# ============================================================

logger.info("🚀 Initializing Recommendation Engine...")

# Load or create data
try:
    df = pd.read_csv('products_data.csv')
    logger.info("✅ Loaded products_data.csv")
except FileNotFoundError:
    logger.warning("⚠️ products_data.csv not found, using sample data")
    df = create_sample_ecommerce_data()

# Rename columns to match recommenders format
df = df.rename(columns={
    'customer_id': 'userID',
    'product_id': 'itemID',
    'rating': 'rating',
})

# Initialize and train model
logger.info("🤖 Training recommendation model (SAR)...")
model = SARSingleNode(
    similarity_type="cosine",
    timedecay_formula="linear"
)

try:
    model.fit(df)
    logger.info("✅ Model trained successfully!")
except Exception as e:
    logger.error(f"❌ Model training failed: {e}")
    raise

# Store metadata
model_metadata = {
    "total_customers": df['userID'].nunique(),
    "total_products": df['itemID'].nunique(),
    "total_interactions": len(df),
    "trained_at": datetime.now(),
    "algorithm": "SAR (Simple Algorithm for Recommendation)"
}

logger.info(f"📊 Dataset: {model_metadata['total_customers']} customers, "
            f"{model_metadata['total_products']} products, "
            f"{model_metadata['total_interactions']} interactions")


# ============================================================
# API ENDPOINTS
# ============================================================

@app.get("/", tags=["Health"])
def read_root():
    """Welcome endpoint"""
    return {
        "message": "🛍️ Product Recommendation Engine API",
        "docs": "Visit http://localhost:8000/docs for API documentation",
        "redoc": "Visit http://localhost:8000/redoc for alternative documentation"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    """
    Health check endpoint - verify the service is running
    
    Returns:
        - status: Current service status
        - model_loaded: Whether the ML model is ready
        - total_customers: Number of customers in training data
        - total_products: Number of products in catalog
    """
    return HealthResponse(
        status="healthy",
        model_loaded=True,
        total_customers=model_metadata["total_customers"],
        total_products=model_metadata["total_products"]
    )


@app.post("/recommend", response_model=RecommendationResponse, tags=["Recommendations"])
def get_recommendations(request: RecommendationRequest):
    """
    Get product recommendations for a customer
    
    Args:
        customer_id: The customer ID to get recommendations for
        top_k: Number of recommendations to return (1-100)
        remove_seen: Whether to exclude products the customer already viewed/purchased
    
    Returns:
        List of recommended products with scores and ranks
    
    Example:
        ```json
        {
            "customer_id": 1001,
            "top_k": 5,
            "remove_seen": true
        }
        ```
    """
    logger.info(f"📥 Recommendation request: customer_id={request.customer_id}, top_k={request.top_k}")
    
    try:
        # Generate recommendations
        recommendations = model.recommend_k_items(
            df,
            top_k=request.top_k,
            remove_seen=request.remove_seen
        )
        
        # Filter for this customer
        customer_recs = recommendations[recommendations['userID'] == request.customer_id]
        
        if customer_recs.empty:
            logger.warning(f"⚠️ No recommendations found for customer {request.customer_id}")
            raise HTTPException(
                status_code=404,
                detail=f"No recommendations found for customer_id {request.customer_id}"
            )
        
        # Format response
        rec_list = []
        for idx, (_, row) in enumerate(customer_recs.head(request.top_k).iterrows(), 1):
            rec_list.append(
                ProductRecommendation(
                    product_id=str(row['itemID']),
                    score=float(row['prediction']),
                    rank=idx
                )
            )
        
        logger.info(f"✅ Generated {len(rec_list)} recommendations for customer {request.customer_id}")
        
        return RecommendationResponse(
            customer_id=request.customer_id,
            recommendations=rec_list,
            timestamp=datetime.now()
        )
    
    except Exception as e:
        logger.error(f"❌ Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/recommend-bulk", response_model=BulkRecommendationResponse, tags=["Recommendations"])
def get_bulk_recommendations(request: BulkRecommendationRequest):
    """
    Get recommendations for multiple customers at once
    
    Useful for:
    - Batch processing
    - Generating recommendations for all customers
    - Pre-computing recommendations for caching
    
    Args:
        customer_ids: List of customer IDs
        top_k: Number of recommendations per customer
    
    Returns:
        Recommendations for all requested customers
    
    Example:
        ```json
        {
            "customer_ids": [1001, 1002, 1003],
            "top_k": 5
        }
        ```
    """
    logger.info(f"📥 Bulk recommendation request: {len(request.customer_ids)} customers")
    
    all_recs = []
    total_count = 0
    
    for customer_id in request.customer_ids:
        try:
            rec_response = get_recommendations(
                RecommendationRequest(
                    customer_id=customer_id,
                    top_k=request.top_k
                )
            )
            all_recs.append(rec_response)
            total_count += len(rec_response.recommendations)
        except HTTPException as e:
            logger.warning(f"⚠️ Skipped customer {customer_id}: {e.detail}")
            continue
    
    logger.info(f"✅ Generated {total_count} recommendations for {len(all_recs)} customers")
    
    return BulkRecommendationResponse(
        recommendations=all_recs,
        total_recommendations=total_count
    )


@app.get("/model-info", tags=["Model"])
def get_model_info():
    """Get information about the trained model"""
    return {
        "algorithm": model_metadata["algorithm"],
        "trained_at": model_metadata["trained_at"].isoformat(),
        "total_customers": model_metadata["total_customers"],
        "total_products": model_metadata["total_products"],
        "total_interactions": model_metadata["total_interactions"],
        "model_version": "1.0.0",
        "api_version": "1.0.0"
    }


@app.get("/customer/{customer_id}", tags=["Recommendations"])
def get_customer_recommendations(
    customer_id: int = Field(..., description="Customer ID", example=1001),
    top_k: int = Query(5, ge=1, le=100, description="Number of recommendations")
):
    """
    Quick endpoint to get recommendations using path parameter
    
    Usage: GET /customer/1001?top_k=5
    """
    return get_recommendations(
        RecommendationRequest(
            customer_id=customer_id,
            top_k=top_k,
            remove_seen=True
        )
    )


# ============================================================
# ERROR HANDLING
# ============================================================

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    """Handle validation errors"""
    return {"detail": f"Validation error: {str(exc)}"}


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info("=" * 60)
    logger.info("🚀 Starting Recommendation API Server")
    logger.info("=" * 60)
    logger.info("📍 Swagger UI: http://localhost:8000/docs")
    logger.info("📍 ReDoc UI: http://localhost:8000/redoc")
    logger.info("📍 OpenAPI JSON: http://localhost:8000/openapi.json")
    logger.info("=" * 60)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
