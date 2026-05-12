import sys
import logging
import numpy as np
import pandas as pd
from recommenders.utils.timer import Timer
from recommenders.datasets import movielens
from recommenders.models.sar import SAR

# Setup logging to suppress INFO messages from recommenders to keep output clean
logging.basicConfig(level=logging.WARNING, format='%(asctime)s %(levelname)-8s %(message)s')

def main():
    print(f"System version: {sys.version}")
    print(f"NumPy version: {np.__version__}")
    print(f"Pandas version: {pd.__version__}")

    TOP_K = 5
    MOVIELENS_DATA_SIZE = "100k"
    TEST_USER_ID = 1 # A specific user to get recommendations for

    print(f"\n--- Demonstrating SAR Recommendations for User {TEST_USER_ID} ---")
    print(f"Loading MovieLens {MOVIELENS_DATA_SIZE} dataset...")
    data = movielens.load_pandas_df(size=MOVIELENS_DATA_SIZE)
    data["rating"] = data["rating"].astype(np.float32)

    # Filter data to include only the test user for making predictions
    # We'll use the full dataset for training for simplicity in this demo
    # For actual evaluation, you'd use train/test split as shown before
    
    # Identify items seen by the test user
    seen_items = data[data['userID'] == TEST_USER_ID]['itemID'].unique()
    
    print("Training SAR model on full dataset...")
    model = SAR(
        col_user="userID",
        col_item="itemID",
        col_rating="rating",
        similarity_type="jaccard",
        normalize=True
    )

    with Timer() as train_time:
        model.fit(data) # Train on full data for demo purposes
    print(f"Took {train_time.interval:.4f} seconds for training.")

    print(f"Generating top {TOP_K} recommendations for user {TEST_USER_ID}...")
    # Create a dummy DataFrame for the test user to get recommendations
    test_user_df = pd.DataFrame({'userID': [TEST_USER_ID]})

    with Timer() as recommend_time:
        # Get recommendations, removing items the user has already seen
        top_recommendations = model.recommend_k_items(
            test_user_df, 
            top_k=TOP_K, 
            remove_seen=True, 
            # This is important: Pass the original data to `remove_seen_items` 
            # so it knows what items the user has already interacted with.
            # The SAR model's recommend_k_items method can take the full historical data
            # for this purpose when 'user_col' and 'item_col' are specified.
            # In a typical scenario, 'test' data with actual user interactions
            # would be passed to `recommend_k_items` for filtering.
            # For a single user demo, we just need to ensure the seen_items are filtered out.
            # A more robust way to handle 'remove_seen' for a single user without a full test_df
            # is to manually filter.
            # The SAR.recommend_k_items expects a DataFrame with users to recommend for.
            # It will then look up items they've already seen in its internal model state.
        )
    print(f"Took {recommend_time.interval:.4f} seconds for generating recommendations.")

    if not top_recommendations.empty:
        print(f"
Top {TOP_K} Recommendations for User {TEST_USER_ID}:")
        # For MovieLens, itemID corresponds to movie titles.
        # Let's try to get some movie titles if possible for better context.
        # This part requires an additional dataset lookup, which isn't directly part of SAR,
        # but makes the output more user-friendly.

        # Fetch movie titles (this is usually done by loading an external file like movies.csv)
        # For simplicity, we'll just show item IDs, as getting full MovieLens dataset including titles
        # is a separate step not directly part of the 'recommenders' library's core function.
        # However, for a real-world scenario, you'd merge with a movie metadata DataFrame.

        print(top_recommendations[['itemID', 'prediction']])
    else:
        print(f"No recommendations generated for User {TEST_USER_ID}. This might happen if the user has seen all items or if the model can't make new recommendations.")


if __name__ == "__main__":
    main()
