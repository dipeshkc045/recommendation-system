"""
Ecommerce Product Recommendation Script
========================================
This is a complete working example for building product recommendations.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Import recommenders
from recommenders.models.sar.sar_singlenode import SARSingleNode
from recommenders.datasets.python_splitters import python_random_split
from recommenders.evaluation.python_evaluation import (
    precision_at_k,
    recall_at_k,
    ndcg_at_k,
    map_at_k
)

# ============================================================
# PART 1: CREATE SAMPLE ECOMMERCE DATA
# ============================================================

def create_sample_ecommerce_data():
    """
    Create sample ecommerce transaction data.
    Replace this with your real data!
    """
    np.random.seed(42)
    
    # Parameters
    n_customers = 100
    n_products = 50
    n_transactions = 500
    
    data = {
        'customer_id': np.random.randint(1000, 1000 + n_customers, n_transactions),
        'product_id': np.random.randint(5000, 5000 + n_products, n_transactions),
        'rating': np.random.choice([1, 2, 3, 4, 5], n_transactions, p=[0.1, 0.1, 0.2, 0.3, 0.3]),
        'purchase_date': [datetime.now() - timedelta(days=np.random.randint(0, 365)) 
                         for _ in range(n_transactions)]
    }
    
    df = pd.DataFrame(data)
    
    # Remove duplicates (same customer can't rate same product multiple times)
    df = df.drop_duplicates(subset=['customer_id', 'product_id'], keep='first')
    
    # Convert timestamp to integer
    df['timestamp'] = df['purchase_date'].astype(int) // 10**9
    
    return df[['customer_id', 'product_id', 'rating', 'timestamp']]


def load_ecommerce_data(csv_file=None):
    """
    Load ecommerce data from CSV file.
    
    CSV should have columns:
    - customer_id
    - product_id
    - rating (1-5 stars, or 1 for implicit feedback)
    - timestamp or purchase_date
    """
    if csv_file is None:
        print("Creating sample ecommerce data...")
        df = create_sample_ecommerce_data()
        print(f"Created {len(df)} sample transactions")
        return df
    else:
        print(f"Loading data from {csv_file}...")
        df = pd.read_csv(csv_file)
        
        # Validate columns
        required_cols = {'customer_id', 'product_id', 'rating'}
        if not required_cols.issubset(df.columns):
            raise ValueError(f"CSV must have columns: {required_cols}")
        
        # Convert timestamp if needed
        if 'purchase_date' in df.columns and 'timestamp' not in df.columns:
            df['timestamp'] = pd.to_datetime(df['purchase_date']).astype(int) // 10**9
        elif 'timestamp' not in df.columns:
            df['timestamp'] = pd.to_datetime(datetime.now()).astype(int) // 10**9
        
        return df


# ============================================================
# PART 2: PREPARE DATA FOR RECOMMENDER
# ============================================================

def prepare_data(df):
    """
    Prepare data in the format expected by recommenders library.
    """
    # Rename columns
    df = df.copy()
    df = df.rename(columns={
        'customer_id': 'userID',
        'product_id': 'itemID'
    })
    
    print("\nData Summary:")
    print(f"  Unique customers: {df['userID'].nunique()}")
    print(f"  Unique products: {df['itemID'].nunique()}")
    print(f"  Total transactions: {len(df)}")
    print(f"  Avg rating: {df['rating'].mean():.2f}")
    print(f"  Rating distribution:")
    print(df['rating'].value_counts().sort_index())
    
    return df


# ============================================================
# PART 3: TRAIN RECOMMENDATION MODEL
# ============================================================

def train_recommendation_model(train_data):
    """
    Train SAR (Simple Average Recommender) model.
    Best for ecommerce - fast and accurate.
    """
    print("\nTraining SAR model...")
    
    model = SARSingleNode()
    
    model.fit(train_data)
    print("✓ Model training complete!")
    
    return model


# ============================================================
# PART 4: GENERATE RECOMMENDATIONS
# ============================================================

def generate_recommendations(model, test_data, top_k=10):
    """
    Generate product recommendations for customers.
    """
    print(f"\nGenerating top-{top_k} recommendations...")
    
    recommendations = model.recommend_k_items(
        test_data,
        top_k=top_k,
        remove_seen=True  # Don't recommend products they already bought
    )
    
    print(f"✓ Generated {len(recommendations)} recommendations")
    
    return recommendations


# ============================================================
# PART 5: EVALUATE MODEL
# ============================================================

def evaluate_model(test_data, recommendations):
    """
    Evaluate recommendation quality using standard metrics.
    """
    print("\nEvaluating model performance...")
    
    k = 10
    
    precision = precision_at_k(test_data, recommendations, k=k)
    recall = recall_at_k(test_data, recommendations, k=k)
    ndcg = ndcg_at_k(test_data, recommendations, k=k)
    map_score = map_at_k(test_data, recommendations, k=k)
    
    print("\nMetrics (higher is better):")
    print(f"  Precision@{k}: {precision:.4f}  (% of recommendations customer liked)")
    print(f"  Recall@{k}: {recall:.4f}     (% of customer likes we captured)")
    print(f"  NDCG@{k}: {ndcg:.4f}         (ranking quality)")
    print(f"  MAP: {map_score:.4f}          (mean average precision)")
    
    # Interpretation
    print("\nInterpretation:")
    if precision > 0.2:
        print(f"  ✓ Good precision ({precision:.1%}) - recommendations are relevant")
    else:
        print(f"  ⚠ Low precision ({precision:.1%}) - try different algorithm")
    
    return {
        'precision': precision,
        'recall': recall,
        'ndcg': ndcg,
        'map': map_score
    }


# ============================================================
# PART 6: DEPLOY RECOMMENDATIONS
# ============================================================

def get_customer_recommendations(recommendations, customer_id, top_k=10):
    """
    Get recommendations for a specific customer.
    """
    customer_recs = recommendations[
        recommendations['userID'] == customer_id
    ].head(top_k)
    
    return customer_recs[['itemID', 'prediction']].reset_index(drop=True)


def save_recommendations(recommendations, filename='product_recommendations.csv'):
    """
    Save recommendations to CSV for deployment.
    """
    recommendations.to_csv(filename, index=False)
    print(f"\n✓ Recommendations saved to {filename}")
    
    # Also create a summary by customer
    summary = recommendations.groupby('userID').agg({
        'itemID': lambda x: ', '.join(map(str, x.head(10))),
        'prediction': 'mean'
    }).reset_index()
    summary.columns = ['customer_id', 'top_10_products', 'avg_score']
    
    summary_file = filename.replace('.csv', '_summary.csv')
    summary.to_csv(summary_file, index=False)
    print(f"✓ Summary saved to {summary_file}")


# ============================================================
# PART 7: MAIN EXECUTION
# ============================================================

def main():
    """
    Complete ecommerce recommendation pipeline.
    """
    print("=" * 60)
    print("ECOMMERCE PRODUCT RECOMMENDATION SYSTEM")
    print("=" * 60)
    
    # Step 1: Load data
    print("\n[STEP 1] Loading ecommerce data...")
    
    # Option A: Use sample data (for testing)
    df = load_ecommerce_data()
    
    # Option B: Load your CSV file
    # df = load_ecommerce_data('your_ecommerce_data.csv')
    
    # Step 2: Prepare data
    print("\n[STEP 2] Preparing data...")
    df = prepare_data(df)
    
    # Step 3: Split into train/test
    print("\n[STEP 3] Splitting data (80% train, 20% test)...")
    train, test = python_random_split(
        df,
        ratio=0.8  # 80/20 split
    )
    print(f"  Train set: {len(train)} transactions")
    print(f"  Test set: {len(test)} transactions")
    
    # Step 4: Train model
    print("\n[STEP 4] Training recommendation model...")
    model = train_recommendation_model(train)
    
    # Step 5: Generate recommendations
    print("\n[STEP 5] Generating recommendations...")
    # Use training data to get recommendations for customers we know about
    recommendations = generate_recommendations(model, train, top_k=10)
    
    # Step 6: Evaluate
    print("\n[STEP 6] Evaluating model...")
    metrics = evaluate_model(test, recommendations)
    
    # Step 7: Show examples
    print("\n[STEP 7] Sample recommendations:")
    print("-" * 60)
    
    # Get a few sample customers
    sample_customers = recommendations['userID'].unique()[:5]
    
    for customer_id in sample_customers:
        customer_recs = get_customer_recommendations(recommendations, customer_id, top_k=5)
        print(f"\nCustomer {customer_id}:")
        print(customer_recs.to_string(index=False))
    
    # Step 8: Save recommendations
    print("\n[STEP 8] Saving recommendations...")
    save_recommendations(recommendations)
    
    print("\n" + "=" * 60)
    print("✓ RECOMMENDATION PIPELINE COMPLETE!")
    print("=" * 60)
    
    return model, recommendations, metrics


# ============================================================
# ADVANCED: CUSTOM USE CASES
# ============================================================

def recommend_by_category(recommendations, product_categories, category):
    """
    Recommend only products in a specific category.
    """
    # Merge with category info
    recs_with_category = recommendations.merge(
        product_categories[['itemID', 'category']],
        on='itemID'
    )
    
    # Filter by category
    category_recs = recs_with_category[
        recs_with_category['category'] == category
    ]
    
    return category_recs


def recommend_with_price_constraint(recommendations, products, max_price):
    """
    Recommend products under a price limit.
    """
    # Merge with price info
    recs_with_price = recommendations.merge(
        products[['itemID', 'price']],
        on='itemID'
    )
    
    # Filter by price
    budget_recs = recs_with_price[
        recs_with_price['price'] <= max_price
    ]
    
    return budget_recs


def get_trending_products(df, days=30):
    """
    Get trending products (most purchased recently).
    """
    cutoff_date = datetime.now() - timedelta(days=days)
    cutoff_timestamp = int(cutoff_date.timestamp())
    
    recent_purchases = df[df['timestamp'] >= cutoff_timestamp]
    
    trending = recent_purchases.groupby('itemID').size().sort_values(ascending=False)
    
    return trending


# ============================================================
# RUN THE PIPELINE
# ============================================================

if __name__ == "__main__":
    # Run the complete pipeline
    model, recommendations, metrics = main()
    
    # Optional: Try custom use cases
    # category_recs = recommend_by_category(recommendations, products_df, 'Electronics')
    # budget_recs = recommend_with_price_constraint(recommendations, products_df, max_price=100)
    # trending = get_trending_products(df, days=30)
