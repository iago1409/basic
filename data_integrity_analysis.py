#!/usr/bin/env python3
"""
Data Integrity Analysis for eSocial Integration System
Investigates the orphaned event data issue where events reference non-existent workers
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

class DataIntegrityAnalyzer:
    """Analyzes data integrity issues in the eSocial system"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    async def analyze_worker_event_relationships(self):
        """Analyze worker-event relationships and identify orphaned data"""
        print("🔍 ANALYZING WORKER-EVENT RELATIONSHIPS")
        print("=" * 60)
        
        try:
            # Get all workers and events
            workers_response = await self.client.get(f"{API_BASE_URL}/workers")
            events_response = await self.client.get(f"{API_BASE_URL}/events")
            
            if workers_response.status_code != 200 or events_response.status_code != 200:
                print("❌ Failed to retrieve workers or events")
                return
            
            workers = workers_response.json()
            events = events_response.json()
            
            print(f"📊 Found {len(workers)} workers and {len(events)} events")
            
            # Create worker lookups
            worker_by_id = {worker['id']: worker for worker in workers}
            worker_by_cpf = {}
            
            for worker in workers:
                # Check different possible CPF locations
                cpf = None
                if 'cpf' in worker:
                    cpf = worker['cpf']
                elif 'personal_data' in worker and 'cpf' in worker['personal_data']:
                    cpf = worker['personal_data']['cpf']
                
                if cpf:
                    worker_by_cpf[cpf] = worker
            
            print(f"📋 Worker ID lookup: {len(worker_by_id)} entries")
            print(f"📋 Worker CPF lookup: {len(worker_by_cpf)} entries")
            
            # Analyze events
            orphaned_events = []
            valid_events = []
            events_by_worker_id = {}
            
            for event in events:
                event_id = event.get('id')
                worker_id = event.get('worker_id')
                
                if worker_id:
                    if worker_id in worker_by_id:
                        valid_events.append(event)
                        if worker_id not in events_by_worker_id:
                            events_by_worker_id[worker_id] = []
                        events_by_worker_id[worker_id].append(event)
                    else:
                        orphaned_events.append(event)
                else:
                    orphaned_events.append(event)
            
            print(f"\n📈 RELATIONSHIP ANALYSIS:")
            print(f"✅ Valid events: {len(valid_events)}")
            print(f"❌ Orphaned events: {len(orphaned_events)}")
            
            # Detailed analysis of orphaned events
            if orphaned_events:
                print(f"\n🔍 ORPHANED EVENTS ANALYSIS:")
                print("-" * 40)
                
                orphaned_worker_ids = set()
                for event in orphaned_events:
                    worker_id = event.get('worker_id')
                    if worker_id:
                        orphaned_worker_ids.add(worker_id)
                    
                    event_data = event.get('event_data', {})
                    worker_cpf = event_data.get('worker_cpf')
                    worker_name = event_data.get('worker_name')
                    
                    print(f"Event ID: {event['id']}")
                    print(f"  Referenced Worker ID: {worker_id}")
                    print(f"  Worker CPF in event: {worker_cpf}")
                    print(f"  Worker Name in event: {worker_name}")
                    
                    # Check if worker with this CPF exists
                    if worker_cpf and worker_cpf in worker_by_cpf:
                        existing_worker = worker_by_cpf[worker_cpf]
                        print(f"  ✅ Worker with CPF {worker_cpf} EXISTS with ID: {existing_worker['id']}")
                        print(f"  🔄 MISMATCH: Event references {worker_id}, but worker has ID {existing_worker['id']}")
                    else:
                        print(f"  ❌ No worker found with CPF {worker_cpf}")
                    print()
                
                print(f"📊 Unique orphaned worker IDs: {len(orphaned_worker_ids)}")
                for worker_id in orphaned_worker_ids:
                    print(f"  - {worker_id}")
            
            # Check for potential CPF matches
            print(f"\n🔄 POTENTIAL CPF MATCHES:")
            print("-" * 40)
            
            potential_fixes = []
            for event in orphaned_events:
                event_data = event.get('event_data', {})
                worker_cpf = event_data.get('worker_cpf')
                
                if worker_cpf and worker_cpf in worker_by_cpf:
                    existing_worker = worker_by_cpf[worker_cpf]
                    potential_fixes.append({
                        'event_id': event['id'],
                        'current_worker_id': event.get('worker_id'),
                        'correct_worker_id': existing_worker['id'],
                        'worker_cpf': worker_cpf,
                        'worker_name': event_data.get('worker_name')
                    })
            
            if potential_fixes:
                print(f"Found {len(potential_fixes)} events that can be fixed by updating worker_id:")
                for fix in potential_fixes:
                    print(f"  Event {fix['event_id'][:20]}...")
                    print(f"    Current worker_id: {fix['current_worker_id']}")
                    print(f"    Correct worker_id: {fix['correct_worker_id']}")
                    print(f"    Worker CPF: {fix['worker_cpf']}")
                    print(f"    Worker Name: {fix['worker_name']}")
                    print()
            else:
                print("No events can be automatically fixed by updating worker_id")
            
            return {
                'total_workers': len(workers),
                'total_events': len(events),
                'valid_events': len(valid_events),
                'orphaned_events': len(orphaned_events),
                'potential_fixes': potential_fixes,
                'orphaned_worker_ids': list(orphaned_worker_ids)
            }
            
        except Exception as e:
            print(f"❌ Exception during analysis: {str(e)}")
            return None
    
    async def analyze_schema_issues(self):
        """Analyze schema issues in batches and queries collections"""
        print("\n🔍 ANALYZING SCHEMA ISSUES")
        print("=" * 60)
        
        # Test batches collection
        try:
            batches_response = await self.client.get(f"{API_BASE_URL}/batches")
            if batches_response.status_code == 200:
                batches = batches_response.json()
                print(f"✅ Batches collection accessible: {len(batches)} records")
                
                if batches:
                    print("📋 Sample batch structure:")
                    sample_batch = batches[0]
                    for key, value in sample_batch.items():
                        print(f"  {key}: {type(value).__name__}")
            else:
                print(f"❌ Batches collection error: {batches_response.status_code}")
                print(f"   Response: {batches_response.text}")
        except Exception as e:
            print(f"❌ Batches collection exception: {str(e)}")
        
        # Test queries collection
        try:
            queries_response = await self.client.get(f"{API_BASE_URL}/queries")
            if queries_response.status_code == 200:
                queries = queries_response.json()
                print(f"✅ Queries collection accessible: {len(queries)} records")
                
                if queries:
                    print("📋 Sample query structure:")
                    sample_query = queries[0]
                    for key, value in sample_query.items():
                        print(f"  {key}: {type(value).__name__}")
            else:
                print(f"❌ Queries collection error: {queries_response.status_code}")
                print(f"   Response: {queries_response.text}")
        except Exception as e:
            print(f"❌ Queries collection exception: {str(e)}")
    
    async def run_analysis(self):
        """Run complete data integrity analysis"""
        print("🚀 STARTING DATA INTEGRITY ANALYSIS")
        print("=" * 80)
        
        # Analyze worker-event relationships
        relationship_analysis = await self.analyze_worker_event_relationships()
        
        # Analyze schema issues
        await self.analyze_schema_issues()
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 DATA INTEGRITY ANALYSIS SUMMARY")
        print("=" * 80)
        
        if relationship_analysis:
            print(f"Total Workers: {relationship_analysis['total_workers']}")
            print(f"Total Events: {relationship_analysis['total_events']}")
            print(f"Valid Events: {relationship_analysis['valid_events']}")
            print(f"Orphaned Events: {relationship_analysis['orphaned_events']}")
            print(f"Potential Fixes Available: {len(relationship_analysis['potential_fixes'])}")
            
            if relationship_analysis['orphaned_events'] > 0:
                print("\n🚨 CRITICAL DATA INTEGRITY ISSUE:")
                print("Events reference non-existent workers")
                print("This needs to be resolved for proper system operation")
                
                if relationship_analysis['potential_fixes']:
                    print("\n✅ GOOD NEWS:")
                    print("Some events can be fixed by updating worker_id references")
                    print("Workers with matching CPFs exist in the database")
        
        print("\n" + "=" * 80)
        return relationship_analysis

async def main():
    """Main analysis execution"""
    async with DataIntegrityAnalyzer() as analyzer:
        result = await analyzer.run_analysis()
        return result

if __name__ == "__main__":
    result = asyncio.run(main())