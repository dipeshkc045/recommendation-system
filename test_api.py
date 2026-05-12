"""
Test script for the Recommendation API
Run this after starting the API server to test all endpoints
"""

import requests
import json
from time import sleep

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("\n" + "="*60)
    print("🏥 Testing Health Check")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200, "Health check failed!"
    print("✅ Health check passed!")


def test_model_info():
    """Test model info endpoint"""
    print("\n" + "="*60)
    print("📊 Testing Model Info")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/model-info")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200, "Model info failed!"
    print("✅ Model info retrieved!")


def test_recommendations():
    """Test recommendation endpoint"""
    print("\n" + "="*60)
    print("🎯 Testing Recommendations")
    print("="*60)
    
    payload = {
        "customer_id": 1001,
        "top_k": 5,
        "remove_seen": True
    }
    
    print(f"Request: {json.dumps(payload, indent=2)}")
    
    response = requests.post(f"{BASE_URL}/recommend", json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200, "Recommendations failed!"
    print("✅ Recommendations retrieved!")


def test_path_endpoint():
    """Test path-based endpoint"""
    print("\n" + "="*60)
    print("🔗 Testing Path Endpoint")
    print("="*60)
    
    url = f"{BASE_URL}/customer/1002?top_k=3"
    print(f"URL: {url}")
    
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200, "Path endpoint failed!"
    print("✅ Path endpoint works!")


def test_bulk_recommendations():
    """Test bulk recommendations endpoint"""
    print("\n" + "="*60)
    print("📦 Testing Bulk Recommendations")
    print("="*60)
    
    payload = {
        "customer_ids": [1001, 1002, 1003],
        "top_k": 3
    }
    
    print(f"Request: {json.dumps(payload, indent=2)}")
    
    response = requests.post(f"{BASE_URL}/recommend-bulk", json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200, "Bulk recommendations failed!"
    print("✅ Bulk recommendations retrieved!")


def main():
    print("\n" + "🧪 RECOMMENDATION API TEST SUITE" + "\n")
    
    # Wait for server
    max_retries = 5
    for i in range(max_retries):
        try:
            requests.get(f"{BASE_URL}/health")
            print("✅ Connected to API server!\n")
            break
        except requests.exceptions.ConnectionError:
            if i == max_retries - 1:
                print("❌ Could not connect to API server!")
                print("Make sure the server is running: python recommendation_api.py")
                return
            print(f"⏳ Waiting for server... ({i+1}/{max_retries})")
            sleep(1)
    
    # Run tests
    try:
        test_health()
        test_model_info()
        test_recommendations()
        test_path_endpoint()
        test_bulk_recommendations()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\n🎉 Your API is working correctly!")
        print(f"📍 Swagger UI: {BASE_URL}/docs")
        print(f"📍 ReDoc UI: {BASE_URL}/redoc")
        print("\n")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return False
    
    return True


if __name__ == "__main__":
    main()
