#!/usr/bin/env python3
"""
Data Migration Script: Fix Orphaned Events
Updates event worker_id references to match existing workers by CPF
"""

import pymongo
import os
from datetime import datetime

def get_database():
    """Get database connection"""
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    db_name = os.environ.get('DB_NAME', 'esocial_system')
    client = pymongo.MongoClient(mongo_url)
    return client[db_name]

def fix_orphaned_events():
    """Fix orphaned events by updating worker_id references based on CPF matching"""
    print("🔧 STARTING DATA MIGRATION: Fix Orphaned Events")
    print("=" * 60)
    
    db = get_database()
    
    # Get all workers and create CPF lookup
    workers = list(db.workers.find({}))
    worker_by_cpf = {}
    
    for worker in workers:
        cpf = worker.get('cpf')
        if cpf:
            worker_by_cpf[cpf] = worker
    
    print(f"📊 Found {len(workers)} workers")
    print(f"📊 Created CPF lookup for {len(worker_by_cpf)} workers")
    
    # Get all events
    events = list(db.events.find({}))
    print(f"📊 Found {len(events)} events")
    
    # Analyze and fix orphaned events
    fixed_count = 0
    orphaned_count = 0
    valid_count = 0
    
    for event in events:
        event_id = event.get('id')
        worker_id = event.get('worker_id')
        
        # Check if worker exists with this ID
        existing_worker = db.workers.find_one({"id": worker_id})
        
        if existing_worker:
            valid_count += 1
            continue
        
        # Event is orphaned, try to fix by CPF
        worker_cpf = event.get('worker_cpf')  # Direct field
        if not worker_cpf and 'event_data' in event:
            worker_cpf = event['event_data'].get('worker_cpf')
        
        if worker_cpf and worker_cpf in worker_by_cpf:
            correct_worker = worker_by_cpf[worker_cpf]
            correct_worker_id = correct_worker['id']
            
            print(f"🔄 Fixing event {event_id}")
            print(f"   Old worker_id: {worker_id}")
            print(f"   New worker_id: {correct_worker_id}")
            print(f"   Worker CPF: {worker_cpf}")
            print(f"   Worker Name: {correct_worker.get('nome', 'Unknown')}")
            
            # Update event
            update_result = db.events.update_one(
                {"id": event_id},
                {
                    "$set": {
                        "worker_id": correct_worker_id,
                        "updated_at": datetime.now()
                    }
                }
            )
            
            if update_result.modified_count > 0:
                fixed_count += 1
                print("   ✅ Updated successfully")
            else:
                print("   ❌ Update failed")
        else:
            orphaned_count += 1
            print(f"❌ Cannot fix event {event_id} - no worker found with CPF {worker_cpf}")
    
    print("\n" + "=" * 60)
    print("📊 MIGRATION SUMMARY")
    print(f"✅ Valid events: {valid_count}")
    print(f"🔄 Fixed events: {fixed_count}")
    print(f"❌ Still orphaned: {orphaned_count}")
    print(f"📈 Total events: {len(events)}")
    
    if fixed_count > 0:
        print(f"\n🎉 Successfully fixed {fixed_count} orphaned events!")
    
    if orphaned_count > 0:
        print(f"\n⚠️  {orphaned_count} events still orphaned and need manual intervention")
    
    return {
        'total_events': len(events),
        'valid_events': valid_count,
        'fixed_events': fixed_count,
        'orphaned_events': orphaned_count
    }

if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    from pathlib import Path
    
    # Load backend environment
    backend_env_path = Path("/app/backend/.env")
    if backend_env_path.exists():
        load_dotenv(backend_env_path)
        print(f"📋 Loaded environment from {backend_env_path}")
    
    try:
        result = fix_orphaned_events()
        print(f"\n🏁 Migration completed successfully!")
    except Exception as e:
        print(f"\n❌ Migration failed: {str(e)}")
        import traceback
        traceback.print_exc()