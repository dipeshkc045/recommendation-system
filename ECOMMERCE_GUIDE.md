# 🛍️ ECOMMERCE PRODUCT RECOMMENDATION GUIDE

Learn how to build product recommendations for your ecommerce store using this project.

---

## 📊 OVERVIEW

You can use this recommendation engine to suggest products to customers based on:
- **Purchase history** - What they bought before
- **Browsing behavior** - What they viewed
- **Ratings** - What they liked
- **Similar customers** - What others like them bought
- **Product features** - Similar products

---

## 🎯 QUICK EXAMPLE: 5-Minute Setup

### Your Data Format

Create a CSV file with your product data:

**`products_data.csv`**
```
customer_id,product_id,rating,purchase_date
1001,P-2001,5,2024-01-15
1001,P-2003,4,2024-01-16
1002,P-2001,5,2024-01-15
1002,P-2005,3,2024-01-18
1003,P-2003,4,2024-01-20
...
```

**Required columns:**
- `customer_id` - Unique customer identifier
- `product_id` - Unique product identifier  
- `rating` - 1-5 stars (or implicit: just use 1 for all rows)
- `timestamp` or `purchase_date` - When they rated/bought it

### Build Recommendations in 10 Lines

```python
import pandas as pd
from recommenders.models.sar.sar_singlenode import SARSingleNode
from recommenders.datasets.python_splitters import python_random_split
from recommenders.evaluation.python_evaluation import precision_at_k

# 1. Load your ecommerce data
df = pd.read_csv("products_data.csv")

# 2. Rename columns to match recommenders format
df = df.rename(columns={
    'customer_id': 'userID',
    'product_id': 'itemID',
    'rating': 'rating',
    'purchase_date': 'timestamp'
})

# 3. Train model
model = SARSingleNode()
model.fit(df)

# 4. Get recommendations for all customers (top 5 products)
recommendations = model.recommend_k_items(df, top_k=5, remove_seen=True)

# 5. Save recommendations
recommendations.to_csv("product_recommendations.csv", index=False)
print(recommendations.head())
```

**Output:**
```
userID  itemID  prediction
1001    P-2005  0.8500
1001    P-2004  0.7200
1001    P-2007  0.6100
1001    P-2008  0.5200
1001    P-2009  0.4800
1002    P-2003  0.9100
...
```

---

## 📈 COMPLETE ECOMMERCE IMPLEMENTATION

### Step 1: Prepare Your Data

```python
import pandas as pd
import numpy as np

# Load your sales data
sales = pd.read_csv("sales.csv")

# Check what you have
print(sales.head())
print(sales.columns)
print(f"Total transactions: {len(sales)}")
print(f"Unique customers: {sales['customer_id'].nunique()}")
print(f"Unique products: {sales['product_id'].nunique()}")

# Expected columns (rename to match)
sales = sales.rename(columns={
    'cust_id': 'userID',
    'prod_id': 'itemID',
    'star_rating': 'rating',
    'purchase_time': 'timestamp'
})

# Handle missing ratings (implicit feedback)
if 'rating' not in sales.columns:
    sales['rating'] = 1  # Implicit: just bought = interested

# Convert timestamp to integer if needed
if 'timestamp' in sales.columns:
    sales['timestamp'] = pd.to_datetime(sales['timestamp']).astype(int) // 10**9

print(sales.head())
```

### Step 2: Split Data (Train/Test)

```python
from recommenders.datasets.python_splitters import python_random_split

# Split: 80% train, 20% test
train, test = python_random_split(
    sales,
    test_size=0.2,
    random_state=42
)

print(f"Training set: {len(train)} transactions")
print(f"Test set: {len(test)} transactions")
```

### Step 3: Choose & Train Algorithm

#### **Option A: SAR (Fast, Good for Most Cases)**
```python
from recommenders.models.sar.sar_singlenode import SARSingleNode

model = SARSingleNode(
    similarity_type="cosine",  # How similar products are
    timedecay_formula="linear"  # Recent purchases weighted more
)

model.fit(train)
```

**Best for:**
- Fast recommendations
- E-commerce websites
- Small to medium catalogs
- Real-time suggestions

#### **Option B: LightGBM (Better Rankings)**
```python
from recommenders.models.lightgbm_utility import LGBMUtility

model = LGBMUtility()
model.fit(train)
```

**Best for:**
- Ranking products by likelihood
- Complex product features
- Personalized rankings

#### **Option C: ALS (Large Scale)**
```python
from pyspark.ml.recommendation import ALS
from pyspark.sql import SparkSession

# Need PySpark for this
spark = SparkSession.builder.appName("recommendation").getOrCreate()

# Convert to Spark DataFrame
train_spark = spark.createDataFrame(train)

model = ALS(
    maxIter=5,
    regParam=0.09,
    userCol="userID",
    itemCol="itemID",
    ratingCol="rating",
    coldStartStrategy="drop"
)

model = model.fit(train_spark)
```

**Best for:**
- Massive catalogs (100k+ products)
- Large customer base (1M+ users)
- Distributed processing

### Step 4: Generate Recommendations

```python
# Get top 10 product recommendations per customer
recommendations = model.recommend_k_items(
    test,
    top_k=10,
    remove_seen=True,  # Don't recommend products they already bought
    k_user=None,
    k_item=None
)

print(recommendations.head(20))

# Show specific customer's recommendations
customer_id = 1001
customer_recs = recommendations[recommendations['userID'] == customer_id]
print(f"\nTop 10 recommendations for customer {customer_id}:")
print(customer_recs)
```

### Step 5: Evaluate Performance

```python
from recommenders.evaluation.python_evaluation import (
    precision_at_k,
    recall_at_k,
    ndcg_at_k,
    mean_average_precision_at_k
)

# Calculate metrics
k = 10

precision = precision_at_k(test, recommendations, k=k)
recall = recall_at_k(test, recommendations, k=k)
ndcg = ndcg_at_k(test, recommendations, k=k)
map_score = mean_average_precision_at_k(test, recommendations, k=k)

print("Model Performance Metrics:")
print(f"Precision@{k}: {precision:.4f}")  # % of recommendations customer liked
print(f"Recall@{k}: {recall:.4f}")        # % of likes we captured
print(f"NDCG@{k}: {ndcg:.4f}")            # Quality of ranking
print(f"MAP: {map_score:.4f}")             # Mean average precision

# Interpretation:
# Precision 0.20 = 20% of our recommendations are products they'll like
# Recall 0.15 = We capture 15% of products they would have liked
```

### Step 6: Save & Deploy

```python
# Save recommendations to database
recommendations.to_csv("product_recommendations.csv", index=False)

# Or save to database
# recommendations.to_sql('product_recs', db_connection, if_exists='replace')

# Save trained model
import pickle

with open("recommendation_model.pkl", "wb") as f:
    pickle.dump(model, f)

# Later, load and use:
with open("recommendation_model.pkl", "rb") as f:
    model = pickle.load(f)

# Get new recommendations
new_recs = model.recommend_k_items(new_data, top_k=10)
```

---

## 🏪 REAL ECOMMERCE EXAMPLE

### Your Store Data

**Products:**
- Electronics: phones, laptops, tablets
- Clothing: shirts, pants, shoes
- Books: fiction, non-fiction

**Customers:**
- 10,000 customers
- 500 products
- 50,000 purchase transactions

### Complete Working Code

```python
import pandas as pd
from recommenders.models.sar.sar_singlenode import SARSingleNode
from recommenders.datasets.python_splitters import python_random_split
from recommenders.evaluation.python_evaluation import (
    precision_at_k, recall_at_k, ndcg_at_k
)

# ============================================
# 1. LOAD & PREPARE DATA
# ============================================
print("1. Loading ecommerce data...")
df = pd.read_csv("ecommerce_sales.csv")

# Rename for compatibility
df = df.rename(columns={
    'customer_id': 'userID',
    'product_id': 'itemID',
    'rating': 'rating'
})

print(f"   Loaded {len(df)} transactions")
print(f"   {df['userID'].nunique()} customers")
print(f"   {df['itemID'].nunique()} products")

# ============================================
# 2. SPLIT DATA
# ============================================
print("\n2. Splitting data (80% train, 20% test)...")
train, test = python_random_split(df, test_size=0.2, random_state=42)

# ============================================
# 3. TRAIN MODEL
# ============================================
print("\n3. Training recommendation model...")
model = SARSingleNode()
model.fit(train)
print("   ✓ Model trained!")

# ============================================
# 4. GENERATE RECOMMENDATIONS
# ============================================
print("\n4. Generating product recommendations...")
recommendations = model.recommend_k_items(
    test,
    top_k=10,
    remove_seen=True
)
print(f"   Generated {len(recommendations)} recommendations")

# ============================================
# 5. EVALUATE
# ============================================
print("\n5. Evaluating model performance...")
precision = precision_at_k(test, recommendations, k=10)
recall = recall_at_k(test, recommendations, k=10)
ndcg = ndcg_at_k(test, recommendations, k=10)

print(f"   Precision@10: {precision:.4f}")
print(f"   Recall@10: {recall:.4f}")
print(f"   NDCG@10: {ndcg:.4f}")

# ============================================
# 6. SAVE RESULTS
# ============================================
print("\n6. Saving recommendations...")
recommendations.to_csv("product_recommendations.csv", index=False)
print("   ✓ Saved to product_recommendations.csv")

# ============================================
# 7. SHOW SAMPLE RECOMMENDATIONS
# ============================================
print("\n7. Sample recommendations:")
print(recommendations.head(15))

# ============================================
# 8. GET RECOMMENDATIONS FOR SPECIFIC CUSTOMER
# ============================================
customer_id = test['userID'].iloc[0]
customer_recs = recommendations[recommendations['userID'] == customer_id]

print(f"\nTop 10 products for customer {customer_id}:")
print(customer_recs[['userID', 'itemID', 'prediction']])
```

**Output:**
```
1. Loading ecommerce data...
   Loaded 50000 transactions
   10000 customers
   500 products

2. Splitting data (80% train, 20% test)...

3. Training recommendation model...
   ✓ Model trained!

4. Generating product recommendations...
   Generated 100000 recommendations

5. Evaluating model performance...
   Precision@10: 0.2534
   Recall@10: 0.1847
   NDCG@10: 0.3892

6. Saving recommendations...
   ✓ Saved to product_recommendations.csv

7. Sample recommendations:
   userID itemID prediction
   0   1001   P-205   0.8934
   1   1001   P-312   0.8123
   2   1001   P-418   0.7654
   ...

8. Top 10 products for customer 1001:
   userID itemID prediction
   P-205   0.8934
   P-312   0.8123
   P-418   0.7654
```

---

## 🔧 CUSTOMIZATION FOR ECOMMERCE

### A. Remove Seen Products (Don't Re-recommend)
```python
# Only recommend NEW products customer hasn't bought
recommendations = model.recommend_k_items(
    test,
    top_k=10,
    remove_seen=True  # ← This!
)
```

### B. Recommend by Category

```python
# Load product categories
product_info = pd.read_csv("products.csv")
# product_id, category, price, name

# Get recommendations
recs = model.recommend_k_items(test, top_k=20, remove_seen=True)

# Filter to specific category
electronics_recs = recs.merge(
    product_info[product_info['category'] == 'Electronics'],
    left_on='itemID',
    right_on='product_id'
).head(10)

print(electronics_recs)
```

### C. Price-Weighted Recommendations

```python
# Boost high-margin products
product_margin = pd.read_csv("products.csv")

recs = model.recommend_k_items(test, top_k=20)

# Add margin info
recs = recs.merge(
    product_margin[['product_id', 'margin']],
    left_on='itemID',
    right_on='product_id'
)

# Adjust score by margin
recs['weighted_score'] = recs['prediction'] * (1 + recs['margin'])

# Re-rank and take top 10
recs = recs.sort_values('weighted_score', ascending=False).head(10)

print(recs)
```

### D. Seasonal Recommendations

```python
# Weight recent purchases higher for seasonal products
from datetime import datetime, timedelta

# Last 30 days data gets higher weight
cutoff_date = datetime.now() - timedelta(days=30)
recent_sales = df[df['timestamp'] > cutoff_date]

# Train on recent data
model.fit(recent_sales)
seasonal_recs = model.recommend_k_items(test, top_k=10)
```

---

## 📱 USE CASES

### Use Case 1: Homepage Personalization
```python
# Show "Recommended for You" section
def get_homepage_recommendations(customer_id, num_products=5):
    customer_recs = recommendations[
        recommendations['userID'] == customer_id
    ].head(num_products)
    return customer_recs[['itemID', 'prediction']]
```

### Use Case 2: "Customers Also Bought"
```python
# After product page view
def get_similar_product_buyers(viewed_product_id):
    # Get customers who bought this product
    buyers = train[train['itemID'] == viewed_product_id]['userID']
    
    # Get what else they bought
    also_bought = train[
        train['userID'].isin(buyers)
    ]['itemID'].value_counts().head(10)
    
    return also_bought
```

### Use Case 3: Email Campaign Recommendations
```python
# Generate weekly recommendations
def generate_weekly_recommendations():
    # Get top 10 for each customer
    top_recs = recommendations.groupby('userID').head(10)
    
    # Group by customer
    for customer_id in top_recs['userID'].unique():
        customer_products = top_recs[
            top_recs['userID'] == customer_id
        ]['itemID'].tolist()
        
        # Send email with products
        send_email(customer_id, customer_products)
```

### Use Case 4: Cart Upsell
```python
# If customer has X in cart, recommend Y
def get_cart_recommendations(cart_items):
    # Find customers who bought similar items
    similar_customers = train[
        train['itemID'].isin(cart_items)
    ]['userID']
    
    # What else did they buy?
    recommendations = train[
        train['userID'].isin(similar_customers)
    ]['itemID'].value_counts().head(5)
    
    return recommendations
```

### Use Case 5: Churn Prevention
```python
# Recommend products to inactive customers
def recommend_to_inactive_customers(days_inactive=90):
    last_purchase = customer_activity.groupby('userID')['date'].max()
    
    cutoff = datetime.now() - timedelta(days=days_inactive)
    inactive_customers = last_purchase[
        last_purchase < cutoff
    ].index
    
    # Get their recommendations
    inactive_recs = recommendations[
        recommendations['userID'].isin(inactive_customers)
    ]
    
    return inactive_recs
```

---

## 💾 DATABASE INTEGRATION

### Save to SQLite
```python
import sqlite3

conn = sqlite3.connect('ecommerce.db')

# Save recommendations
recommendations.to_sql(
    'product_recommendations',
    conn,
    if_exists='replace',
    index=False
)

# Query recommendations for customer
query = """
SELECT itemID, prediction 
FROM product_recommendations 
WHERE userID = ? 
ORDER BY prediction DESC 
LIMIT 10
"""

customer_recs = pd.read_sql(query, conn, params=[1001])
conn.close()
```

### Save to PostgreSQL
```python
from sqlalchemy import create_engine

engine = create_engine(
    'postgresql://user:password@localhost/ecommerce'
)

recommendations.to_sql(
    'product_recommendations',
    engine,
    if_exists='replace'
)
```

---

## 🚀 DEPLOYMENT TIPS

### 1. Batch Processing
```bash
# Run daily at midnight to generate recommendations
0 0 * * * python generate_recommendations.py
```

### 2. Real-Time Predictions
```python
def get_recommendation_for_customer(customer_id, top_k=10):
    # Load pre-trained model
    model = load_model('recommendation_model.pkl')
    
    # Get customer's purchase history
    customer_history = get_customer_purchases(customer_id)
    
    # Generate recommendations
    recs = model.recommend_k_items(
        customer_history,
        top_k=top_k,
        remove_seen=True
    )
    
    return recs
```

### 3. API Endpoint
```python
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/recommendations/<customer_id>')
def get_recs(customer_id):
    recs = recommendations[
        recommendations['userID'] == int(customer_id)
    ].head(10)
    
    return jsonify(recs.to_dict(orient='records'))
```

---

## ✅ ECOMMERCE CHECKLIST

- [ ] Prepare sales/transaction data
- [ ] Create CSV with columns: customer_id, product_id, rating, timestamp
- [ ] Split data (80% train, 20% test)
- [ ] Choose algorithm (SAR for most cases)
- [ ] Train model
- [ ] Generate recommendations
- [ ] Evaluate metrics
- [ ] Save recommendations
- [ ] Deploy to website/app
- [ ] Monitor performance

---

## 📊 EXPECTED RESULTS

For typical ecommerce data:
- **Precision@10:** 15-30% (good recommendations)
- **Recall@10:** 10-20% (coverage of customer likes)
- **NDCG@10:** 0.25-0.45 (ranking quality)

---

## 🎓 LEARNING RESOURCES

1. Start with: [QUICK_START.md](QUICK_START.md)
2. Deep dive: `examples/00_quick_start/sar_movielens.ipynb`
3. Advanced: `examples/02_model_collaborative_filtering/`

---

**Ready to build product recommendations? Start now! 🚀**
