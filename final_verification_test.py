#!/usr/bin/env python3
"""
Final Verification Test for eSocial Integration System
Tests using existing data to verify all functionality after data migration
"""

import asyncio
import httpx
import json
import os
from datetime import datetime
from typing import Dict, Any, List
import uuid

# Load environment variables
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')
API_BASE_URL = f"{BACKEND_URL}/api"

class FinalVerificationTester:
    """Final verification tester using existing data"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        self.test_results = []
        self.existing_workers = []
        self.existing_events = []
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    def log_test(self, test_name: str, success: bool, message: str, details: Dict = None):
        """Log test result"""
        result = {
            'test': test_name,
            'success': success,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'details': details or {}
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}: {message}")
        if details and not success:
            print(f"   Details: {details}")
    
    async def test_health_and_services(self):
        """Test system health and all services"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/health")
            
            if response.status_code == 200:
                data = response.json()
                services = data.get('services', {})
                
                expected_services = ['database', 'xml_generator', 'xml_signer', 'esocial_client']
                all_ready = all(
                    services.get(service) in ['connected', 'ready'] 
                    for service in expected_services
                )
                
                self.log_test(
                    "Health and Services", 
                    all_ready, 
                    f"All {len(expected_services)} services are ready",
                    {"services": services}
                )
            else:
                self.log_test(
                    "Health and Services", 
                    False, 
                    f"Health check failed: {response.status_code}"
                )
                
        except Exception as e:
            self.log_test("Health and Services", False, f"Exception: {str(e)}")
    
    async def test_workers_api(self):
        """Test workers API functionality"""
        try:
            # Test list workers
            response = await self.client.get(f"{API_BASE_URL}/workers")
            
            if response.status_code == 200:
                self.existing_workers = response.json()
                worker_count = len(self.existing_workers)
                
                self.log_test(
                    "Workers API - List", 
                    worker_count > 0, 
                    f"Retrieved {worker_count} workers",
                    {"worker_count": worker_count}
                )
                
                # Test individual worker retrieval
                if self.existing_workers:
                    test_worker = self.existing_workers[0]
                    worker_id = test_worker.get('id')
                    
                    worker_response = await self.client.get(f"{API_BASE_URL}/workers/{worker_id}")
                    
                    if worker_response.status_code == 200:
                        worker_data = worker_response.json()
                        self.log_test(
                            "Workers API - Get by ID", 
                            True, 
                            f"Successfully retrieved worker {worker_id[:8]}...",
                            {"worker_cpf": worker_data.get('cpf')}
                        )
                    else:
                        self.log_test(
                            "Workers API - Get by ID", 
                            False, 
                            f"Failed to get worker: {worker_response.status_code}"
                        )
                    
                    # Test CPF lookup if available
                    cpf = test_worker.get('cpf')
                    if cpf:
                        cpf_response = await self.client.get(f"{API_BASE_URL}/workers/cpf/{cpf}")
                        
                        if cpf_response.status_code == 200:
                            self.log_test(
                                "Workers API - Get by CPF", 
                                True, 
                                f"Successfully found worker by CPF {cpf}",
                                {"found_worker_id": cpf_response.json().get('id')}
                            )
                        else:
                            self.log_test(
                                "Workers API - Get by CPF", 
                                False, 
                                f"Failed to find worker by CPF: {cpf_response.status_code}"
                            )
            else:
                self.log_test(
                    "Workers API - List", 
                    False, 
                    f"Failed to list workers: {response.status_code}"
                )
                
        except Exception as e:
            self.log_test("Workers API", False, f"Exception: {str(e)}")
    
    async def test_events_api(self):
        """Test events API functionality"""
        try:
            # Test list all events
            response = await self.client.get(f"{API_BASE_URL}/events")
            
            if response.status_code == 200:
                self.existing_events = response.json()
                event_count = len(self.existing_events)
                
                self.log_test(
                    "Events API - List All", 
                    event_count > 0, 
                    f"Retrieved {event_count} events",
                    {"event_count": event_count}
                )
                
                # Test filtered queries
                test_cases = [
                    {"event_type": "S-2500", "name": "S-2500 Events"},
                    {"event_type": "S-2501", "name": "S-2501 Events"},
                    {"status": "PENDING", "name": "Pending Events"},
                    {"status": "SIGNED", "name": "Signed Events"},
                    {"limit": 3, "name": "Limited Events"}
                ]
                
                for test_case in test_cases:
                    params = {k: v for k, v in test_case.items() if k != 'name'}
                    filter_response = await self.client.get(f"{API_BASE_URL}/events", params=params)
                    
                    if filter_response.status_code == 200:
                        filtered_events = filter_response.json()
                        self.log_test(
                            f"Events API - {test_case['name']}", 
                            True, 
                            f"Retrieved {len(filtered_events)} events with filter",
                            {"filter": params, "count": len(filtered_events)}
                        )
                    else:
                        self.log_test(
                            f"Events API - {test_case['name']}", 
                            False, 
                            f"Filter failed: {filter_response.status_code}"
                        )
            else:
                self.log_test(
                    "Events API - List All", 
                    False, 
                    f"Failed to list events: {response.status_code}"
                )
                
        except Exception as e:
            self.log_test("Events API", False, f"Exception: {str(e)}")
    
    async def test_batches_api(self):
        """Test batches API functionality"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/batches")
            
            if response.status_code == 200:
                batches = response.json()
                batch_count = len(batches)
                
                self.log_test(
                    "Batches API", 
                    True, 
                    f"Successfully retrieved {batch_count} batches",
                    {
                        "batch_count": batch_count,
                        "sample_batch_keys": list(batches[0].keys()) if batches else []
                    }
                )
            else:
                self.log_test(
                    "Batches API", 
                    False, 
                    f"Failed to retrieve batches: {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Batches API", False, f"Exception: {str(e)}")
    
    async def test_queries_api(self):
        """Test queries API functionality"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/queries")
            
            if response.status_code == 200:
                queries = response.json()
                query_count = len(queries)
                
                self.log_test(
                    "Queries API", 
                    True, 
                    f"Successfully retrieved {query_count} queries",
                    {
                        "query_count": query_count,
                        "sample_query_keys": list(queries[0].keys()) if queries else []
                    }
                )
            else:
                self.log_test(
                    "Queries API", 
                    False, 
                    f"Failed to retrieve queries: {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Queries API", False, f"Exception: {str(e)}")
    
    async def test_event_generation(self):
        """Test event generation with existing worker"""
        if not self.existing_workers:
            self.log_test(
                "Event Generation", 
                False, 
                "No existing workers available for testing"
            )
            return
        
        test_worker = self.existing_workers[0]
        worker_id = test_worker.get('id')
        
        try:
            # Test S-2500 event generation
            event_data = {
                "worker_id": worker_id,
                "event_type": "S-2500"
            }
            
            response = await self.client.post(
                f"{API_BASE_URL}/events/generate",
                json=event_data
            )
            
            if response.status_code == 200:
                event = response.json()
                event_id = event.get('id')
                xml_content = event.get('xml_content')
                
                xml_valid = (
                    xml_content and 
                    'evtProcessoTrabalhista' in xml_content and
                    len(xml_content) > 100
                )
                
                self.log_test(
                    "Event Generation - S-2500", 
                    xml_valid, 
                    f"Generated S-2500 event {event_id[:8]}... with valid XML",
                    {
                        "event_id": event_id,
                        "worker_id": worker_id,
                        "xml_length": len(xml_content) if xml_content else 0
                    }
                )
                
                # Test signing the generated event
                if event_id:
                    await self.test_event_signing(event_id)
                    
            else:
                self.log_test(
                    "Event Generation - S-2500", 
                    False, 
                    f"Failed to generate event: {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Event Generation", False, f"Exception: {str(e)}")
    
    async def test_event_signing(self, event_id: str):
        """Test event signing"""
        try:
            response = await self.client.post(f"{API_BASE_URL}/events/{event_id}/sign")
            
            if response.status_code == 200:
                sign_data = response.json()
                signed_xml = sign_data.get('signed_xml_content')
                
                signature_valid = (
                    signed_xml and 
                    'Signature' in signed_xml and
                    'SignedInfo' in signed_xml and
                    'SignatureValue' in signed_xml
                )
                
                self.log_test(
                    "Event Signing", 
                    signature_valid, 
                    f"Successfully signed event {event_id[:8]}...",
                    {
                        "event_id": event_id,
                        "signature_valid": signature_valid,
                        "signed_xml_length": len(signed_xml) if signed_xml else 0
                    }
                )
            else:
                self.log_test(
                    "Event Signing", 
                    False, 
                    f"Failed to sign event: {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Event Signing", False, f"Exception: {str(e)}")
    
    async def test_cpf_query(self):
        """Test CPF query functionality"""
        if not self.existing_workers:
            self.log_test(
                "CPF Query", 
                False, 
                "No existing workers available for CPF query"
            )
            return
        
        test_worker = self.existing_workers[0]
        cpf = test_worker.get('cpf')
        
        if not cpf:
            self.log_test(
                "CPF Query", 
                False, 
                "Test worker has no CPF"
            )
            return
        
        try:
            query_data = {"cpf": cpf}
            response = await self.client.post(
                f"{API_BASE_URL}/query/cpf",
                json=query_data
            )
            
            if response.status_code == 200:
                query_result = response.json()
                
                self.log_test(
                    "CPF Query", 
                    True, 
                    f"Successfully queried eSocial for CPF {cpf}",
                    {
                        "cpf": cpf,
                        "query_id": query_result.get('id'),
                        "status": query_result.get('status')
                    }
                )
            else:
                self.log_test(
                    "CPF Query", 
                    False, 
                    f"Failed to query CPF: {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("CPF Query", False, f"Exception: {str(e)}")
    
    async def test_dashboard_api(self):
        """Test dashboard API if available"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/dashboard")
            
            if response.status_code == 200:
                dashboard_data = response.json()
                
                self.log_test(
                    "Dashboard API", 
                    True, 
                    "Dashboard data retrieved successfully",
                    {
                        "dashboard_keys": list(dashboard_data.keys()),
                        "worker_count": dashboard_data.get('workers', {}).get('total', 0),
                        "event_count": dashboard_data.get('events', {}).get('total', 0)
                    }
                )
            else:
                self.log_test(
                    "Dashboard API", 
                    False, 
                    f"Dashboard API failed: {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Dashboard API", False, f"Exception: {str(e)}")
    
    async def run_final_verification(self):
        """Run all final verification tests"""
        print("🎯 Starting Final Verification Tests")
        print(f"📡 Testing against: {API_BASE_URL}")
        print("=" * 70)
        
        # Core API tests
        await self.test_health_and_services()
        await self.test_workers_api()
        await self.test_events_api()
        await self.test_batches_api()
        await self.test_queries_api()
        await self.test_event_generation()
        await self.test_cpf_query()
        await self.test_dashboard_api()
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 FINAL VERIFICATION SUMMARY")
        print("=" * 70)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['success'])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        # System status
        print(f"\n📈 SYSTEM STATUS:")
        print(f"   Workers in system: {len(self.existing_workers)}")
        print(f"   Events in system: {len(self.existing_events)}")
        
        if failed_tests > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  ❌ {result['test']}: {result['message']}")
        else:
            print("\n🎉 ALL TESTS PASSED! System is fully operational.")
        
        print("\n" + "=" * 70)
        return passed_tests, failed_tests, self.test_results

async def main():
    """Main test execution"""
    async with FinalVerificationTester() as tester:
        passed, failed, results = await tester.run_final_verification()
        
        # Return exit code based on test results
        return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)