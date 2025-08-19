#!/usr/bin/env python3
"""
Quick Backend Functionality Test with Unique Data
"""

import asyncio
import httpx
import json
import os
from datetime import datetime
import uuid

# Load environment variables
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')
API_BASE_URL = f"{BACKEND_URL}/api"

async def quick_functionality_test():
    """Quick test of core functionality with unique data"""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("🚀 Quick Backend Functionality Test")
        print("=" * 50)
        
        # Generate unique CPF
        unique_cpf = str(uuid.uuid4().int)[:11]
        
        # Test worker creation with unique data
        worker_data = {
            "nome": "Test Worker Final Review",
            "cpf": unique_cpf,
            "nis": "17033259504",
            "email": "test.final@email.com",
            "telefone": "11987654321",
            "data_nascimento": "1990-01-01",
            "endereco": {
                "logradouro": "Test Street, 123",
                "bairro": "Test District",
                "cidade": "Test City",
                "uf": "SP",
                "cep": "01310100"
            },
            "labor_lawsuit": {
                "nr_proc_trab": "0001234-56.2023.5.02.0001",
                "dt_decisao": "2023-06-15",
                "valor_devido": 15000.00,
                "dt_nascimento": "1990-01-01",
                "valor_remuneracao": 3500.00,
                "ind_simples": "1"
            },
            "tax_information": {
                "ano_base": "2023",
                "valor_base_calculo": 95000.00,
                "valor_imposto_devido": 8500.00,
                "data_apuracao": "2023-12-31"
            }
        }
        
        # Create worker
        try:
            response = await client.post(f"{API_BASE_URL}/workers", json=worker_data)
            if response.status_code == 200:
                worker = response.json()
                worker_id = worker.get('id')
                print(f"✅ Worker created: {worker_id}")
                
                # Test event generation
                event_data = {"worker_id": worker_id, "event_type": "S-2500"}
                event_response = await client.post(f"{API_BASE_URL}/events/generate", json=event_data)
                
                if event_response.status_code == 200:
                    event = event_response.json()
                    event_id = event.get('id')
                    print(f"✅ Event generated: {event_id}")
                    
                    # Test digital signature
                    sign_response = await client.post(f"{API_BASE_URL}/events/{event_id}/sign")
                    if sign_response.status_code == 200:
                        print("✅ Event signed successfully")
                        
                        # Test batch processing
                        batch_data = {"event_ids": [event_id]}
                        batch_response = await client.post(f"{API_BASE_URL}/batches", json=batch_data)
                        
                        if batch_response.status_code == 200:
                            batch = batch_response.json()
                            batch_id = batch.get('id')
                            print(f"✅ Batch created: {batch_id}")
                            
                            # Test batch sending
                            send_response = await client.post(f"{API_BASE_URL}/batches/{batch_id}/send")
                            if send_response.status_code == 200:
                                print("✅ Batch sent successfully")
                            else:
                                print(f"❌ Batch sending failed: {send_response.status_code}")
                        else:
                            print(f"❌ Batch creation failed: {batch_response.status_code}")
                    else:
                        print(f"❌ Event signing failed: {sign_response.status_code}")
                else:
                    print(f"❌ Event generation failed: {event_response.status_code}")
                
                # Test CPF query
                cpf_query_data = {"cpf": unique_cpf}
                cpf_response = await client.post(f"{API_BASE_URL}/query/cpf", json=cpf_query_data)
                if cpf_response.status_code == 200:
                    print("✅ CPF query successful")
                else:
                    print(f"❌ CPF query failed: {cpf_response.status_code}")
                
                # Cleanup
                delete_response = await client.delete(f"{API_BASE_URL}/workers/{worker_id}")
                if delete_response.status_code == 200:
                    print("✅ Test worker cleaned up")
                
            else:
                print(f"❌ Worker creation failed: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")

if __name__ == "__main__":
    asyncio.run(quick_functionality_test())