#!/usr/bin/env python3
"""
API Integration Validation Script
Tests all critical frontend-backend API endpoints
"""

import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v3"

def test_endpoint(endpoint, params=None, method="GET"):
    """Test an API endpoint and return result"""
    try:
        url = f"{BASE_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url, params=params, timeout=10)
        else:
            response = requests.request(method, url, params=params, timeout=10)
        
        return {
            "status": "✅ PASS" if response.status_code == 200 else f"❌ FAIL ({response.status_code})",
            "endpoint": endpoint,
            "response_time": f"{response.elapsed.total_seconds():.3f}s",
            "data_sample": str(response.json())[:200] + "..." if response.content else "No content"
        }
    except Exception as e:
        return {
            "status": f"❌ ERROR: {str(e)}",
            "endpoint": endpoint,
            "response_time": "N/A",
            "data_sample": "N/A"
        }

def main():
    print("🔍 SimplAlgo API Integration Validation")
    print("=" * 50)
    print(f"Testing against: {BASE_URL}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print()

    # Critical endpoints to test
    endpoints = [
        # Market Data
        ("/quotes", {"i": "NIFTY,BANKNIFTY"}),
        ("/market-data/live", {"symbols": "NIFTY,BANKNIFTY"}),
        ("/historical-data/256265", {"interval": "15minute", "days": "7"}),
        
        # User/Auth (may require authentication)
        ("/user/profile", None),
        ("/user/margins", None),
        
        # Quantitative
        ("/quant/ml-predictions", {"instrument_token": "256265"}),
        ("/alerts", None),
        ("/strategy/performance", None),
        
        # Instruments
        ("/instruments", None),
    ]

    results = []
    for endpoint, params in endpoints:
        print(f"Testing {endpoint}...")
        result = test_endpoint(endpoint, params)
        results.append(result)
        print(f"  {result['status']} - {result['response_time']}")

    print("\n📊 VALIDATION SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for r in results if "✅ PASS" in r['status'])
    total = len(results)
    
    print(f"Total endpoints tested: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success rate: {(passed/total)*100:.1f}%")
    print()
    
    # Detailed results
    for result in results:
        print(f"{result['status']} {result['endpoint']}")
        if "PASS" in result['status']:
            print(f"    Response time: {result['response_time']}")
            print(f"    Sample data: {result['data_sample']}")
        print()

    # Return exit code
    if passed == total:
        print("🎉 All tests passed! Frontend-Backend integration is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the failing endpoints.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
