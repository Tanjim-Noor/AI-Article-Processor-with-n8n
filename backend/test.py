"""
Test Script for n8n AI Article Processing API
============================================

This script provides comprehensive testing utilities for validating the FastAPI backend
and n8n workflow integration.

Usage:
    python test.py             # Run all tests
    python test.py --health    # Test health check only
    python test.py --article   # Test article processing only
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Dict, Any

import httpx
from pydantic import ValidationError


class APITester:
    """Test client for the FastAPI backend."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=120.0)
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    def log_test(self, test_name: str, status: str, details: str = ""):
        """Log test results with timestamp."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        status_icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⏳"
        print(f"[{timestamp}] {status_icon} {test_name}: {status}")
        if details:
            print(f"    {details}")
    
    async def test_health_check(self) -> bool:
        """Test the health check endpoint."""
        try:
            self.log_test("Health Check", "RUNNING")
            
            response = await self.client.get(f"{self.base_url}/health")
            
            if response.status_code == 200:
                data = response.json()
                n8n_status = data.get("n8n_connectivity", "unknown")
                services = data.get("services", {})
                
                details = f"n8n: {n8n_status}, services: {list(services.keys())}"
                self.log_test("Health Check", "PASS", details)
                return True
            else:
                self.log_test("Health Check", "FAIL", f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Health Check", "FAIL", f"Error: {str(e)}")
            return False
    
    async def test_connectivity(self) -> bool:
        """Test n8n connectivity endpoint."""
        try:
            self.log_test("n8n Connectivity", "RUNNING")
            
            response = await self.client.get(f"{self.base_url}/test-connectivity")
            
            if response.status_code == 200:
                data = response.json()
                webhook_url = data.get("webhook_url", "unknown")
                self.log_test("n8n Connectivity", "PASS", f"Webhook: {webhook_url}")
                return True
            else:
                error_detail = response.json().get("detail", "Unknown error")
                self.log_test("n8n Connectivity", "FAIL", f"Error: {error_detail}")
                return False
                
        except Exception as e:
            self.log_test("n8n Connectivity", "FAIL", f"Error: {str(e)}")
            return False
    
    async def test_root_endpoint(self) -> bool:
        """Test the root endpoint."""
        try:
            self.log_test("Root Endpoint", "RUNNING")
            
            response = await self.client.get(f"{self.base_url}/")
            
            if response.status_code == 200:
                data = response.json()
                version = data.get("version", "unknown")
                self.log_test("Root Endpoint", "PASS", f"Version: {version}")
                return True
            else:
                self.log_test("Root Endpoint", "FAIL", f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Root Endpoint", "FAIL", f"Error: {str(e)}")
            return False
    
    async def test_article_processing(self, test_data: Dict[str, Any] = None) -> bool:
        """Test article processing endpoint."""
        try:
            if test_data is None:
                test_data = {
                    "email": "test@example.com",
                    "article_url": "https://www.example.com/sample-article",
                    "session_id": str(uuid.uuid4())
                }
            
            self.log_test("Article Processing", "RUNNING", f"URL: {test_data['article_url']}")
            
            response = await self.client.post(
                f"{self.base_url}/article-processor",
                json=test_data
            )
            
            if response.status_code == 200:
                data = response.json()
                session_id = data.get("session_id", "unknown")
                status = data.get("status", "unknown")
                
                self.log_test("Article Processing", "PASS", f"Session: {session_id}, Status: {status}")
                
                # Print response data for inspection
                print("\n📋 Response Data:")
                print(json.dumps(data, indent=2, default=str))
                return True
            else:
                error_detail = response.json().get("detail", "Unknown error") if response.content else "No response content"
                self.log_test("Article Processing", "FAIL", f"Status: {response.status_code}, Error: {error_detail}")
                return False
                
        except Exception as e:
            self.log_test("Article Processing", "FAIL", f"Error: {str(e)}")
            return False
    
    async def test_sample_article(self) -> bool:
        """Test with a real article URL for end-to-end validation."""
        sample_articles = [
            "https://docs.python.org/3/tutorial/",
            "https://fastapi.tiangolo.com/",
            "https://github.com/encode/httpx"
        ]
        
        for article_url in sample_articles:
            test_data = {
                "email": "test@example.com",
                "article_url": article_url,
                "session_id": str(uuid.uuid4())
            }
            
            success = await self.test_article_processing(test_data)
            if success:
                return True
        
        return False
    
    async def test_input_validation(self) -> bool:
        """Test input validation with invalid data."""
        test_cases = [
            {
                "name": "Invalid Email",
                "data": {
                    "email": "invalid-email",
                    "article_url": "https://example.com",
                    "session_id": str(uuid.uuid4())
                },
                "expected_status": 422
            },
            {
                "name": "Invalid URL",
                "data": {
                    "email": "test@example.com",
                    "article_url": "not-a-url",
                    "session_id": str(uuid.uuid4())
                },
                "expected_status": 422
            },
            {
                "name": "Missing Email",
                "data": {
                    "article_url": "https://example.com",
                    "session_id": str(uuid.uuid4())
                },
                "expected_status": 422
            }
        ]
        
        all_passed = True
        
        for test_case in test_cases:
            try:
                self.log_test(f"Validation - {test_case['name']}", "RUNNING")
                
                response = await self.client.post(
                    f"{self.base_url}/article-processor",
                    json=test_case["data"]
                )
                
                if response.status_code == test_case["expected_status"]:
                    self.log_test(f"Validation - {test_case['name']}", "PASS", f"Status: {response.status_code}")
                else:
                    self.log_test(f"Validation - {test_case['name']}", "FAIL", f"Expected: {test_case['expected_status']}, Got: {response.status_code}")
                    all_passed = False
                    
            except Exception as e:
                self.log_test(f"Validation - {test_case['name']}", "FAIL", f"Error: {str(e)}")
                all_passed = False
        
        return all_passed
    
    async def test_test_endpoint(self) -> bool:
        """Test the built-in test endpoint."""
        try:
            self.log_test("Test Endpoint", "RUNNING")
            
            response = await self.client.post(f"{self.base_url}/test-article")
            
            if response.status_code == 200:
                data = response.json()
                session_id = data.get("session_id", "unknown")
                self.log_test("Test Endpoint", "PASS", f"Session: {session_id}")
                return True
            else:
                error_detail = response.json().get("detail", "Unknown error") if response.content else "No response content"
                self.log_test("Test Endpoint", "FAIL", f"Status: {response.status_code}, Error: {error_detail}")
                return False
                
        except Exception as e:
            self.log_test("Test Endpoint", "FAIL", f"Error: {str(e)}")
            return False
    
    async def run_all_tests(self) -> Dict[str, bool]:
        """Run all tests and return results."""
        print("🚀 Starting API Test Suite")
        print("=" * 50)
        
        results = {}
        
        # Basic tests
        results["root"] = await self.test_root_endpoint()
        results["health"] = await self.test_health_check()
        results["connectivity"] = await self.test_connectivity()
        
        # Validation tests
        results["validation"] = await self.test_input_validation()
        
        # Processing tests
        results["test_endpoint"] = await self.test_test_endpoint()
        results["article_processing"] = await self.test_article_processing()
        
        # Advanced tests (if n8n is connected)
        if results["connectivity"]:
            results["sample_article"] = await self.test_sample_article()
        
        print("\n" + "=" * 50)
        print("📊 Test Results Summary")
        print("=" * 50)
        
        passed = sum(results.values())
        total = len(results)
        
        for test_name, result in results.items():
            status_icon = "✅" if result else "❌"
            print(f"{status_icon} {test_name.replace('_', ' ').title()}: {'PASS' if result else 'FAIL'}")
        
        print(f"\n🎯 Overall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        
        if passed == total:
            print("🎉 All tests passed! The API is working correctly.")
        else:
            print("⚠️  Some tests failed. Check the logs above for details.")
        
        return results


async def main():
    """Main test function."""
    import sys
    
    tester = APITester()
    
    try:
        if len(sys.argv) > 1:
            if "--health" in sys.argv:
                await tester.test_health_check()
            elif "--article" in sys.argv:
                await tester.test_article_processing()
            elif "--connectivity" in sys.argv:
                await tester.test_connectivity()
            elif "--validation" in sys.argv:
                await tester.test_input_validation()
            else:
                print("Usage: python test.py [--health|--article|--connectivity|--validation]")
        else:
            await tester.run_all_tests()
    
    finally:
        await tester.close()


if __name__ == "__main__":
    asyncio.run(main())