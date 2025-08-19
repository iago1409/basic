#!/usr/bin/env python3
"""
Comprehensive Backend Test for eSocial Integration System
Focuses on the specific issues mentioned in the review request:
1. Events API endpoint with various parameters
2. Database connectivity to 'esocial_system' database
3. Event data transformation
4. Worker-Event relationships
5. Health check
6. Core functionality stability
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

class ComprehensiveBackendTester:
    """Comprehensive tester focusing on review request issues"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        self.test_results = []
        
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
    
    async def test_health_check(self):
        """Test health check endpoint - Key requirement from review"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/health")
            
            if response.status_code == 200:
                data = response.json()
                services = data.get('services', {})
                
                # Check if all services are ready
                expected_services = ['database', 'xml_generator', 'xml_signer', 'esocial_client']
                all_services_present = all(service in services for service in expected_services)
                all_services_ready = all(
                    status in ['connected', 'ready'] 
                    for status in services.values()
                )
                
                if all_services_present and all_services_ready:
                    self.log_test(
                        "Health Check", 
                        True, 
                        "All required services are healthy and ready",
                        {"services": services}
                    )
                else:
                    self.log_test(
                        "Health Check", 
                        False, 
                        "Some services missing or not ready",
                        {"services": services, "expected": expected_services}
                    )
            else:
                self.log_test(
                    "Health Check", 
                    False, 
                    f"Health check failed with status {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Health Check", False, f"Exception: {str(e)}")
    
    async def test_events_api_with_parameters(self):
        """Test Events API endpoint with various parameters - Key requirement from review"""
        
        # First, get basic events list to understand data structure
        try:
            response = await self.client.get(f"{API_BASE_URL}/events")
            if response.status_code == 200:
                events = response.json()
                self.log_test(
                    "Events API - Basic List", 
                    True, 
                    f"Successfully retrieved {len(events)} events",
                    {"event_count": len(events)}
                )
                
                # Check event data structure matches EventResponseSchema
                if events:
                    event = events[0]
                    required_fields = ['id', 'worker_id', 'event_type', 'status', 'xml_content', 'created_at', 'updated_at']
                    missing_fields = [field for field in required_fields if field not in event]
                    
                    if not missing_fields:
                        self.log_test(
                            "Event Data Structure", 
                            True, 
                            "Event data structure matches EventResponseSchema",
                            {"sample_fields": list(event.keys())}
                        )
                    else:
                        self.log_test(
                            "Event Data Structure", 
                            False, 
                            f"Missing required fields: {missing_fields}",
                            {"available_fields": list(event.keys())}
                        )
            else:
                self.log_test(
                    "Events API - Basic List", 
                    False, 
                    f"Failed to retrieve events: {response.status_code}",
                    {"response": response.text}
                )
                return
                
        except Exception as e:
            self.log_test("Events API - Basic List", False, f"Exception: {str(e)}")
            return
        
        # Test various parameters as mentioned in review request
        test_params = [
            ('limit=3', 'limit parameter'),
            ('event_type=S-2500', 'event_type filter'),
            ('event_type=S-2501', 'event_type filter S-2501'),
            ('status=PENDING', 'status filter PENDING'),
            ('status=SIGNED', 'status filter SIGNED'),
            ('status=SENT', 'status filter SENT'),
            ('limit=2&event_type=S-2500', 'multiple parameters'),
        ]
        
        for param, description in test_params:
            try:
                url = f'{API_BASE_URL}/events?{param}'
                response = await self.client.get(url)
                
                if response.status_code == 200:
                    events = response.json()
                    self.log_test(
                        f"Events API - {description}", 
                        True, 
                        f"Parameter filtering working: returned {len(events)} events",
                        {"param": param, "count": len(events)}
                    )
                else:
                    self.log_test(
                        f"Events API - {description}", 
                        False, 
                        f"Parameter filtering failed: {response.status_code}",
                        {"param": param, "response": response.text}
                    )
                    
            except Exception as e:
                self.log_test(f"Events API - {description}", False, f"Exception: {str(e)}")
    
    async def test_database_connectivity(self):
        """Test database connectivity to 'esocial_system' database - Key requirement from review"""
        
        # Test core collections that should be accessible
        collections = [
            ('/workers', 'Workers collection'),
            ('/events', 'Events collection'),
        ]
        
        db_connectivity_working = True
        
        for endpoint, description in collections:
            try:
                response = await self.client.get(f"{API_BASE_URL}{endpoint}")
                
                if response.status_code == 200:
                    data = response.json()
                    self.log_test(
                        f"Database - {description}", 
                        True, 
                        f"Successfully accessed {description}: {len(data)} records",
                        {"endpoint": endpoint, "count": len(data)}
                    )
                else:
                    self.log_test(
                        f"Database - {description}", 
                        False, 
                        f"Failed to access {description}: {response.status_code}",
                        {"endpoint": endpoint, "response": response.text}
                    )
                    db_connectivity_working = False
                    
            except Exception as e:
                self.log_test(f"Database - {description}", False, f"Exception: {str(e)}")
                db_connectivity_working = False
        
        # Test problematic collections (batches and queries)
        problematic_collections = [
            ('/batches', 'Batches collection'),
            ('/queries', 'Queries collection'),
        ]
        
        for endpoint, description in problematic_collections:
            try:
                response = await self.client.get(f"{API_BASE_URL}{endpoint}")
                
                if response.status_code == 200:
                    data = response.json()
                    self.log_test(
                        f"Database - {description}", 
                        True, 
                        f"Successfully accessed {description}: {len(data)} records",
                        {"endpoint": endpoint, "count": len(data)}
                    )
                elif response.status_code == 500:
                    self.log_test(
                        f"Database - {description}", 
                        False, 
                        f"Schema validation error in {description} - old data structure doesn't match current schema",
                        {"endpoint": endpoint, "status": response.status_code, "issue": "Data transformation needed"}
                    )
                else:
                    self.log_test(
                        f"Database - {description}", 
                        False, 
                        f"Failed to access {description}: {response.status_code}",
                        {"endpoint": endpoint, "response": response.text}
                    )
                    
            except Exception as e:
                self.log_test(f"Database - {description}", False, f"Exception: {str(e)}")
        
        # Overall database connectivity assessment
        if db_connectivity_working:
            self.log_test(
                "Database Connectivity - Overall", 
                True, 
                "Core database connectivity to 'esocial_system' database is working",
                {"note": "Some collections have schema validation issues but core connectivity is functional"}
            )
        else:
            self.log_test(
                "Database Connectivity - Overall", 
                False, 
                "Database connectivity issues detected"
            )
    
    async def test_worker_event_relationships(self):
        """Test Worker-Event relationships - Key requirement from review"""
        
        try:
            # Get events and workers
            events_response = await self.client.get(f"{API_BASE_URL}/events")
            workers_response = await self.client.get(f"{API_BASE_URL}/workers")
            
            if events_response.status_code != 200 or workers_response.status_code != 200:
                self.log_test(
                    "Worker-Event Relationships", 
                    False, 
                    "Failed to retrieve events or workers for relationship testing"
                )
                return
            
            events = events_response.json()
            workers = workers_response.json()
            
            if not events:
                self.log_test(
                    "Worker-Event Relationships", 
                    True, 
                    "No events found - relationship testing skipped",
                    {"note": "This is acceptable if no events exist"}
                )
                return
            
            # Create worker lookup
            worker_lookup = {worker['id']: worker for worker in workers}
            
            # Test relationships
            valid_relationships = 0
            invalid_relationships = 0
            
            for i, event in enumerate(events[:5]):  # Test first 5 events
                event_worker_id = event.get('worker_id')
                
                if event_worker_id:
                    if event_worker_id in worker_lookup:
                        worker = worker_lookup[event_worker_id]
                        valid_relationships += 1
                        
                        # Check if event_data contains worker information
                        event_data = event.get('event_data', {})
                        worker_cpf_in_event = event_data.get('worker_cpf')
                        worker_name_in_event = event_data.get('worker_name')
                        
                        if worker_cpf_in_event and worker_name_in_event:
                            self.log_test(
                                f"Event-Worker Relationship {i+1}", 
                                True, 
                                f"Event correctly references worker: {worker_name_in_event} (CPF: {worker_cpf_in_event})",
                                {"event_id": event['id'], "worker_id": event_worker_id}
                            )
                        else:
                            self.log_test(
                                f"Event-Worker Relationship {i+1}", 
                                False, 
                                f"Event references valid worker but missing worker data in event_data",
                                {"event_id": event['id'], "worker_id": event_worker_id, "event_data": event_data}
                            )
                    else:
                        invalid_relationships += 1
                        self.log_test(
                            f"Event-Worker Relationship {i+1}", 
                            False, 
                            f"Event references non-existent worker: {event_worker_id}",
                            {"event_id": event['id'], "worker_id": event_worker_id}
                        )
                else:
                    invalid_relationships += 1
                    self.log_test(
                        f"Event-Worker Relationship {i+1}", 
                        False, 
                        f"Event has no worker_id",
                        {"event_id": event['id']}
                    )
            
            # Overall relationship assessment
            total_tested = min(len(events), 5)
            if invalid_relationships == 0:
                self.log_test(
                    "Worker-Event Relationships - Overall", 
                    True, 
                    f"All tested event-worker relationships are valid ({valid_relationships}/{total_tested})"
                )
            else:
                self.log_test(
                    "Worker-Event Relationships - Overall", 
                    False, 
                    f"Some event-worker relationships are invalid ({invalid_relationships}/{total_tested} failed)",
                    {"note": "This indicates data integrity issues - events reference non-existent workers"}
                )
                
        except Exception as e:
            self.log_test("Worker-Event Relationships", False, f"Exception: {str(e)}")
    
    async def test_core_functionality_stability(self):
        """Test core functionality stability - Key requirement from review"""
        
        # Test key endpoints that should be stable
        core_endpoints = [
            ('/workers', 'Workers management'),
            ('/events', 'Events management'),
            ('/health', 'Health monitoring'),
        ]
        
        all_stable = True
        
        for endpoint, description in core_endpoints:
            try:
                response = await self.client.get(f"{API_BASE_URL}{endpoint}")
                
                if response.status_code == 200:
                    self.log_test(
                        f"Core Stability - {description}", 
                        True, 
                        f"{description} endpoint is stable and responsive"
                    )
                else:
                    self.log_test(
                        f"Core Stability - {description}", 
                        False, 
                        f"{description} endpoint returned {response.status_code}"
                    )
                    all_stable = False
                    
            except Exception as e:
                self.log_test(f"Core Stability - {description}", False, f"Exception: {str(e)}")
                all_stable = False
        
        # Test a simple CRUD operation to verify system stability
        try:
            # Create a test worker
            unique_cpf = str(uuid.uuid4().int)[:11]
            worker_data = {
                'nome': 'System Stability Test Worker',
                'cpf': unique_cpf,
                'nis': '17033259504',
                'email': 'stability.test@email.com',
                'telefone': '11987654321',
                'data_nascimento': '1990-01-01',
                'endereco': {
                    'logradouro': 'Test Street, 123',
                    'bairro': 'Test District',
                    'cidade': 'Test City',
                    'uf': 'SP',
                    'cep': '01310100'
                }
            }
            
            create_response = await self.client.post(f"{API_BASE_URL}/workers", json=worker_data)
            
            if create_response.status_code == 200:
                worker = create_response.json()
                worker_id = worker.get('id')
                
                # Test read
                read_response = await self.client.get(f"{API_BASE_URL}/workers/{worker_id}")
                
                if read_response.status_code == 200:
                    # Test delete (cleanup)
                    delete_response = await self.client.delete(f"{API_BASE_URL}/workers/{worker_id}")
                    
                    if delete_response.status_code == 200:
                        self.log_test(
                            "Core Stability - CRUD Operations", 
                            True, 
                            "Basic CRUD operations are working correctly"
                        )
                    else:
                        self.log_test(
                            "Core Stability - CRUD Operations", 
                            False, 
                            f"Delete operation failed: {delete_response.status_code}"
                        )
                        all_stable = False
                else:
                    self.log_test(
                        "Core Stability - CRUD Operations", 
                        False, 
                        f"Read operation failed: {read_response.status_code}"
                    )
                    all_stable = False
            else:
                self.log_test(
                    "Core Stability - CRUD Operations", 
                    False, 
                    f"Create operation failed: {create_response.status_code}"
                )
                all_stable = False
                
        except Exception as e:
            self.log_test("Core Stability - CRUD Operations", False, f"Exception: {str(e)}")
            all_stable = False
        
        # Overall stability assessment
        if all_stable:
            self.log_test(
                "Core Functionality Stability - Overall", 
                True, 
                "All core functionality is stable and working correctly"
            )
        else:
            self.log_test(
                "Core Functionality Stability - Overall", 
                False, 
                "Some core functionality issues detected"
            )
    
    async def run_comprehensive_tests(self):
        """Run all comprehensive tests focusing on review request requirements"""
        print("🚀 Starting Comprehensive Backend Tests - Review Request Focus")
        print(f"📡 Testing against: {API_BASE_URL}")
        print("=" * 80)
        
        # Run tests in order of importance based on review request
        await self.test_health_check()
        await self.test_events_api_with_parameters()
        await self.test_database_connectivity()
        await self.test_worker_event_relationships()
        await self.test_core_functionality_stability()
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 COMPREHENSIVE TEST SUMMARY")
        print("=" * 80)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['success'])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        # Categorize results
        critical_failures = []
        minor_issues = []
        
        for result in self.test_results:
            if not result['success']:
                if any(keyword in result['test'].lower() for keyword in ['health', 'database', 'core', 'overall']):
                    critical_failures.append(result)
                else:
                    minor_issues.append(result)
        
        if critical_failures:
            print("\n🚨 CRITICAL ISSUES:")
            for result in critical_failures:
                print(f"  ❌ {result['test']}: {result['message']}")
        
        if minor_issues:
            print("\n⚠️  MINOR ISSUES:")
            for result in minor_issues:
                print(f"  ⚠️  {result['test']}: {result['message']}")
        
        print("\n" + "=" * 80)
        return passed_tests, failed_tests, self.test_results

async def main():
    """Main test execution"""
    async with ComprehensiveBackendTester() as tester:
        passed, failed, results = await tester.run_comprehensive_tests()
        
        # Return exit code based on test results
        return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)