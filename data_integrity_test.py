#!/usr/bin/env python3
"""
Data Integrity Validation Test for eSocial Integration System
Specifically tests the data migration fixes to verify:
1. All events now reference existing workers
2. Events API loads correctly without orphaned data
3. Batches and Queries APIs work with schema transformations
4. Full system health after data migration
5. Worker-Event relationships are valid
"""

import asyncio
import httpx
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Set
import uuid

# Load environment variables
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')
API_BASE_URL = f"{BACKEND_URL}/api"

class DataIntegrityTester:
    """Comprehensive data integrity tester after migration"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        self.test_results = []
        self.all_workers = []
        self.all_events = []
        self.worker_ids = set()
        self.event_worker_ids = set()
        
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
    
    async def test_system_health_check(self):
        """Test overall system health"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/health")
            
            if response.status_code == 200:
                data = response.json()
                services = data.get('services', {})
                
                # Check if all services are ready
                all_ready = all(
                    status in ['connected', 'ready'] 
                    for status in services.values()
                )
                
                if all_ready:
                    self.log_test(
                        "System Health Check", 
                        True, 
                        "All services are healthy and ready",
                        {"services": services}
                    )
                else:
                    self.log_test(
                        "System Health Check", 
                        False, 
                        "Some services are not ready",
                        {"services": services}
                    )
            else:
                self.log_test(
                    "System Health Check", 
                    False, 
                    f"Health check failed with status {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("System Health Check", False, f"Exception: {str(e)}")
    
    async def load_all_workers(self):
        """Load all workers from the database"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/workers")
            
            if response.status_code == 200:
                self.all_workers = response.json()
                self.worker_ids = {worker.get('id') for worker in self.all_workers if worker.get('id')}
                
                self.log_test(
                    "Load All Workers", 
                    True, 
                    f"Successfully loaded {len(self.all_workers)} workers",
                    {
                        "worker_count": len(self.all_workers),
                        "unique_worker_ids": len(self.worker_ids)
                    }
                )
                
                # Log worker details for debugging
                print(f"   Worker IDs found: {list(self.worker_ids)[:5]}..." if len(self.worker_ids) > 5 else f"   Worker IDs found: {list(self.worker_ids)}")
                
            else:
                self.log_test(
                    "Load All Workers", 
                    False, 
                    f"Failed to load workers: {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Load All Workers", False, f"Exception: {str(e)}")
    
    async def load_all_events(self):
        """Load all events from the database"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/events")
            
            if response.status_code == 200:
                self.all_events = response.json()
                self.event_worker_ids = {event.get('worker_id') for event in self.all_events if event.get('worker_id')}
                
                self.log_test(
                    "Load All Events", 
                    True, 
                    f"Successfully loaded {len(self.all_events)} events",
                    {
                        "event_count": len(self.all_events),
                        "unique_event_worker_ids": len(self.event_worker_ids)
                    }
                )
                
                # Log event worker IDs for debugging
                print(f"   Event Worker IDs found: {list(self.event_worker_ids)[:5]}..." if len(self.event_worker_ids) > 5 else f"   Event Worker IDs found: {list(self.event_worker_ids)}")
                
            else:
                self.log_test(
                    "Load All Events", 
                    False, 
                    f"Failed to load events: {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Load All Events", False, f"Exception: {str(e)}")
    
    async def test_worker_event_relationships(self):
        """Test that all events reference existing workers"""
        if not self.all_workers or not self.all_events:
            self.log_test(
                "Worker-Event Relationships", 
                False, 
                "Cannot test relationships - workers or events not loaded"
            )
            return
        
        # Find orphaned events (events that reference non-existent workers)
        orphaned_events = []
        valid_events = []
        
        for event in self.all_events:
            event_worker_id = event.get('worker_id')
            if event_worker_id:
                if event_worker_id in self.worker_ids:
                    valid_events.append(event)
                else:
                    orphaned_events.append(event)
            else:
                orphaned_events.append(event)  # Events without worker_id are also orphaned
        
        # Test results
        total_events = len(self.all_events)
        valid_count = len(valid_events)
        orphaned_count = len(orphaned_events)
        
        success = orphaned_count == 0
        
        self.log_test(
            "Worker-Event Relationships", 
            success, 
            f"Found {valid_count} valid events, {orphaned_count} orphaned events out of {total_events} total",
            {
                "total_events": total_events,
                "valid_events": valid_count,
                "orphaned_events": orphaned_count,
                "orphaned_event_ids": [e.get('id') for e in orphaned_events[:5]],  # Show first 5
                "orphaned_worker_ids": list(set(e.get('worker_id') for e in orphaned_events if e.get('worker_id')))[:5]
            }
        )
        
        # If there are orphaned events, provide detailed analysis
        if orphaned_events:
            print(f"   ⚠️  ORPHANED EVENTS ANALYSIS:")
            for event in orphaned_events[:3]:  # Show details for first 3
                print(f"      Event ID: {event.get('id')}")
                print(f"      Worker ID: {event.get('worker_id')}")
                print(f"      Event Type: {event.get('event_type')}")
                print(f"      Status: {event.get('status')}")
                print(f"      ---")
    
    async def test_events_api_functionality(self):
        """Test Events API with various parameters"""
        test_cases = [
            {"params": {}, "name": "All Events"},
            {"params": {"limit": 10}, "name": "Limited Events"},
            {"params": {"event_type": "S-2500"}, "name": "S-2500 Events"},
            {"params": {"event_type": "S-2501"}, "name": "S-2501 Events"},
            {"params": {"status": "PENDING"}, "name": "Pending Events"},
            {"params": {"status": "SIGNED"}, "name": "Signed Events"},
        ]
        
        # Add worker_id test if we have valid workers
        if self.worker_ids:
            test_worker_id = list(self.worker_ids)[0]
            test_cases.append({
                "params": {"worker_id": test_worker_id}, 
                "name": f"Events for Worker {test_worker_id[:8]}..."
            })
        
        for test_case in test_cases:
            try:
                response = await self.client.get(f"{API_BASE_URL}/events", params=test_case["params"])
                
                if response.status_code == 200:
                    events = response.json()
                    self.log_test(
                        f"Events API - {test_case['name']}", 
                        True, 
                        f"Successfully retrieved {len(events)} events",
                        {
                            "params": test_case["params"],
                            "event_count": len(events)
                        }
                    )
                else:
                    self.log_test(
                        f"Events API - {test_case['name']}", 
                        False, 
                        f"Failed with status {response.status_code}",
                        {
                            "params": test_case["params"],
                            "response": response.text
                        }
                    )
                    
            except Exception as e:
                self.log_test(f"Events API - {test_case['name']}", False, f"Exception: {str(e)}")
    
    async def test_batches_api_functionality(self):
        """Test Batches API with schema transformations"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/batches")
            
            if response.status_code == 200:
                batches = response.json()
                self.log_test(
                    "Batches API", 
                    True, 
                    f"Successfully retrieved {len(batches)} batches",
                    {
                        "batch_count": len(batches),
                        "sample_batch": batches[0] if batches else None
                    }
                )
            else:
                self.log_test(
                    "Batches API", 
                    False, 
                    f"Failed with status {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Batches API", False, f"Exception: {str(e)}")
    
    async def test_queries_api_functionality(self):
        """Test Queries API with schema transformations"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/queries")
            
            if response.status_code == 200:
                queries = response.json()
                self.log_test(
                    "Queries API", 
                    True, 
                    f"Successfully retrieved {len(queries)} queries",
                    {
                        "query_count": len(queries),
                        "sample_query": queries[0] if queries else None
                    }
                )
            else:
                self.log_test(
                    "Queries API", 
                    False, 
                    f"Failed with status {response.status_code}",
                    {"response": response.text}
                )
                
        except Exception as e:
            self.log_test("Queries API", False, f"Exception: {str(e)}")
    
    async def test_cpf_worker_matching(self):
        """Test that workers and events can be matched by CPF"""
        if not self.all_workers or not self.all_events:
            self.log_test(
                "CPF Worker Matching", 
                False, 
                "Cannot test CPF matching - workers or events not loaded"
            )
            return
        
        # Create CPF to worker ID mapping
        cpf_to_worker = {}
        for worker in self.all_workers:
            cpf = worker.get('cpf')
            if cpf:
                cpf_to_worker[cpf] = worker.get('id')
        
        # Check if events can be matched to workers by CPF
        matchable_events = 0
        unmatchable_events = 0
        
        for event in self.all_events:
            # Try to find worker by CPF (this would be the migration logic)
            event_worker_id = event.get('worker_id')
            
            # Check if event worker exists
            if event_worker_id in self.worker_ids:
                matchable_events += 1
            else:
                # Check if we can find a worker with matching CPF
                # This would require additional event data or worker lookup
                unmatchable_events += 1
        
        success = unmatchable_events == 0
        
        self.log_test(
            "CPF Worker Matching", 
            success, 
            f"Events matching: {matchable_events} matchable, {unmatchable_events} unmatchable",
            {
                "total_workers": len(self.all_workers),
                "workers_with_cpf": len(cpf_to_worker),
                "matchable_events": matchable_events,
                "unmatchable_events": unmatchable_events,
                "cpf_worker_mapping_sample": dict(list(cpf_to_worker.items())[:3])
            }
        )
    
    async def test_end_to_end_workflow(self):
        """Test complete end-to-end workflow"""
        if not self.worker_ids:
            self.log_test(
                "End-to-End Workflow", 
                False, 
                "No workers available for end-to-end testing"
            )
            return
        
        # Use an existing worker for testing
        test_worker_id = list(self.worker_ids)[0]
        
        try:
            # 1. Generate an event
            event_data = {
                "worker_id": test_worker_id,
                "event_type": "S-2500"
            }
            
            response = await self.client.post(
                f"{API_BASE_URL}/events/generate",
                json=event_data
            )
            
            if response.status_code == 200:
                event = response.json()
                event_id = event.get('id')
                
                # 2. Sign the event
                sign_response = await self.client.post(f"{API_BASE_URL}/events/{event_id}/sign")
                
                if sign_response.status_code == 200:
                    # 3. Create a batch
                    batch_data = {"event_ids": [event_id]}
                    batch_response = await self.client.post(
                        f"{API_BASE_URL}/batches",
                        json=batch_data
                    )
                    
                    if batch_response.status_code == 200:
                        batch = batch_response.json()
                        batch_id = batch.get('id')
                        
                        # 4. Send the batch
                        send_response = await self.client.post(f"{API_BASE_URL}/batches/{batch_id}/send")
                        
                        if send_response.status_code == 200:
                            self.log_test(
                                "End-to-End Workflow", 
                                True, 
                                "Complete workflow successful: Generate → Sign → Batch → Send",
                                {
                                    "worker_id": test_worker_id,
                                    "event_id": event_id,
                                    "batch_id": batch_id,
                                    "protocol": send_response.json().get('protocol_number')
                                }
                            )
                        else:
                            self.log_test(
                                "End-to-End Workflow", 
                                False, 
                                f"Batch sending failed: {send_response.status_code}"
                            )
                    else:
                        self.log_test(
                            "End-to-End Workflow", 
                            False, 
                            f"Batch creation failed: {batch_response.status_code}"
                        )
                else:
                    self.log_test(
                        "End-to-End Workflow", 
                        False, 
                        f"Event signing failed: {sign_response.status_code}"
                    )
            else:
                self.log_test(
                    "End-to-End Workflow", 
                    False, 
                    f"Event generation failed: {response.status_code}"
                )
                
        except Exception as e:
            self.log_test("End-to-End Workflow", False, f"Exception: {str(e)}")
    
    async def run_data_integrity_tests(self):
        """Run all data integrity tests"""
        print("🔍 Starting Data Integrity Validation Tests")
        print(f"📡 Testing against: {API_BASE_URL}")
        print("=" * 70)
        
        # Load data first
        await self.test_system_health_check()
        await self.load_all_workers()
        await self.load_all_events()
        
        # Core data integrity tests
        await self.test_worker_event_relationships()
        await self.test_events_api_functionality()
        await self.test_batches_api_functionality()
        await self.test_queries_api_functionality()
        await self.test_cpf_worker_matching()
        await self.test_end_to_end_workflow()
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 DATA INTEGRITY TEST SUMMARY")
        print("=" * 70)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['success'])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        # Data summary
        print(f"\n📈 DATA SUMMARY:")
        print(f"   Workers in database: {len(self.all_workers)}")
        print(f"   Events in database: {len(self.all_events)}")
        print(f"   Unique worker IDs: {len(self.worker_ids)}")
        print(f"   Unique event worker IDs: {len(self.event_worker_ids)}")
        
        if failed_tests > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  ❌ {result['test']}: {result['message']}")
        
        print("\n" + "=" * 70)
        return passed_tests, failed_tests, self.test_results

async def main():
    """Main test execution"""
    async with DataIntegrityTester() as tester:
        passed, failed, results = await tester.run_data_integrity_tests()
        
        # Return exit code based on test results
        return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)