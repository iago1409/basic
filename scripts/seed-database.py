#!/usr/bin/env python3
"""
eSocial Integration System - Database Seeder
Populates the database with realistic dummy data for testing
"""

import sys
import os
import uuid
from datetime import datetime, date, timedelta
import random
from decimal import Decimal

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

try:
    import pymongo
    from bson import ObjectId
except ImportError:
    print("PyMongo not found. Installing...")
    os.system("pip install pymongo")
    import pymongo
    from bson import ObjectId

def connect_to_database():
    """Connect to MongoDB"""
    try:
        # Try local MongoDB first
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        db = client["esocial_db"]
        
        # Test connection
        db.admin.command('ismaster')
        print("✓ Connected to MongoDB successfully")
        return db
    except Exception as e:
        print(f"❌ Error connecting to MongoDB: {e}")
        print("Make sure MongoDB is running on localhost:27017")
        sys.exit(1)

def clear_existing_data(db):
    """Clear existing test data"""
    print("🧹 Clearing existing data...")
    
    collections = ['workers', 'events', 'batches', 'queries']
    for collection_name in collections:
        result = db[collection_name].delete_many({})
        print(f"   Deleted {result.deleted_count} documents from {collection_name}")

def generate_cpf():
    """Generate a valid CPF number"""
    def calculate_digit(cpf_digits):
        total = sum(int(digit) * weight for digit, weight in zip(cpf_digits, range(len(cpf_digits) + 1, 1, -1)))
        remainder = total % 11
        return 0 if remainder < 2 else 11 - remainder

    # Generate first 9 digits
    cpf_digits = [random.randint(0, 9) for _ in range(9)]
    
    # Calculate check digits
    cpf_digits.append(calculate_digit(cpf_digits))
    cpf_digits.append(calculate_digit(cpf_digits))
    
    return ''.join(map(str, cpf_digits))

def generate_worker_data():
    """Generate realistic worker data"""
    
    first_names = [
        "João", "Maria", "José", "Ana", "Antonio", "Francisca", "Carlos", "Antonia",
        "Paulo", "Adriana", "Pedro", "Juliana", "Lucas", "Marcia", "Luiz", "Fernanda",
        "Marcos", "Patricia", "Luis", "Aline", "Francisco", "Sandra", "Alexandre",
        "Renata", "Daniel", "Cristiane", "Fabio", "Juliane", "Rafael", "Marta",
        "Bruno", "Vanessa", "Diego", "Carla", "Rodrigo", "Simone", "Fernando",
        "Tatiana", "Gustavo", "Luciana", "Leonardo", "Priscila", "Ricardo", "Amanda"
    ]
    
    last_names = [
        "Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves",
        "Pereira", "Lima", "Gomes", "Ribeiro", "Carvalho", "Ramos", "Almeida",
        "Lopes", "Soares", "Fernandes", "Vieira", "Barbosa", "Rocha", "Dias",
        "Monteiro", "Mendes", "Freitas", "Martins", "Costa", "Pinto", "Moura",
        "Cunha", "Cavalcanti", "Cardoso", "Nascimento", "Araújo", "Moreira"
    ]
    
    streets = [
        "Rua das Flores", "Av. Paulista", "Rua Augusta", "Rua Oscar Freire",
        "Av. Rebouças", "Rua Consolação", "Av. Faria Lima", "Rua Teodoro Sampaio",
        "Av. Brasil", "Rua XV de Novembro", "Av. Rio Branco", "Rua da Paz",
        "Av. Ipiranga", "Rua São Bento", "Av. São João", "Rua Direita"
    ]
    
    neighborhoods = [
        "Centro", "Vila Madalena", "Pinheiros", "Jardins", "Moema", "Vila Olímpia",
        "Brooklin", "Morumbi", "Itaim Bibi", "Perdizes", "Higienópolis", "Liberdade",
        "Bela Vista", "República", "Sé", "Consolação"
    ]
    
    cities = [
        {"city": "São Paulo", "uf": "SP", "cep_prefix": "01"},
        {"city": "Rio de Janeiro", "uf": "RJ", "cep_prefix": "20"},
        {"city": "Belo Horizonte", "uf": "MG", "cep_prefix": "30"},
        {"city": "Salvador", "uf": "BA", "cep_prefix": "40"},
        {"city": "Fortaleza", "uf": "CE", "cep_prefix": "60"},
        {"city": "Brasília", "uf": "DF", "cep_prefix": "70"},
        {"city": "Curitiba", "uf": "PR", "cep_prefix": "80"},
        {"city": "Recife", "uf": "PE", "cep_prefix": "50"}
    ]
    
    # Generate 50 workers
    workers = []
    
    for i in range(50):
        city_info = random.choice(cities)
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        
        # Generate birth date (between 18 and 65 years old)
        birth_year = random.randint(1959, 2005)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)
        birth_date = date(birth_year, birth_month, birth_day)
        
        # Generate labor lawsuit data for some workers
        has_lawsuit = random.choice([True, False, False])  # 33% chance
        labor_lawsuit = None
        if has_lawsuit:
            lawsuit_year = random.randint(2020, 2024)
            lawsuit_month = random.randint(1, 12)
            lawsuit_day = random.randint(1, 28)
            decision_date = date(lawsuit_year, lawsuit_month, lawsuit_day)
            
            labor_lawsuit = {
                "nr_proc_trab": f"{random.randint(1000000, 9999999):07d}-{random.randint(10, 99)}.{lawsuit_year}.5.{random.randint(1, 24):02d}.{random.randint(1, 9999):04d}",
                "dt_decisao": decision_date.strftime("%Y-%m-%d"),
                "valor_devido": round(random.uniform(1000.0, 50000.0), 2),
                "dt_nascimento": birth_date.strftime("%Y-%m-%d"),
                "valor_remuneracao": round(random.uniform(1200.0, 15000.0), 2),
                "ind_simples": random.choice(["S", "N"])
            }
        
        # Generate tax information for some workers
        has_tax_info = random.choice([True, False])
        tax_information = None
        if has_tax_info and labor_lawsuit:
            tax_year = random.randint(2020, 2024)
            tax_information = {
                "ano_base": str(tax_year),
                "valor_base_calculo": round(random.uniform(5000.0, 100000.0), 2),
                "valor_imposto_devido": round(random.uniform(500.0, 10000.0), 2),
                "data_apuracao": f"{tax_year}-12-31"
            }
        
        worker = {
            "id": str(uuid.uuid4()),
            "nome": f"{first_name} {last_name}",
            "cpf": generate_cpf(),
            "nis": f"{random.randint(10000000000, 99999999999)}",
            "email": f"{first_name.lower()}.{last_name.lower()}@email.com",
            "telefone": f"({random.randint(11, 99)}) 9{random.randint(1000, 9999)}-{random.randint(1000, 9999)}",
            "data_nascimento": birth_date.strftime("%Y-%m-%d"),
            "endereco": {
                "logradouro": f"{random.choice(streets)}, {random.randint(1, 9999)}",
                "bairro": random.choice(neighborhoods),
                "cidade": city_info["city"],
                "uf": city_info["uf"],
                "cep": f"{city_info['cep_prefix']}{random.randint(100, 999)}-{random.randint(100, 999)}"
            },
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        if labor_lawsuit:
            worker["labor_lawsuit"] = labor_lawsuit
            
        if tax_information:
            worker["tax_information"] = tax_information
        
        workers.append(worker)
    
    return workers

def generate_events_data(workers, db):
    """Generate events for workers with labor lawsuits"""
    events = []
    
    # Find workers with labor lawsuits
    workers_with_lawsuits = [w for w in workers if "labor_lawsuit" in w]
    
    print(f"📝 Found {len(workers_with_lawsuits)} workers with labor lawsuits")
    
    for worker in workers_with_lawsuits:
        # Generate S-2500 event (Labor Lawsuit)
        event_s2500 = {
            "id": str(uuid.uuid4()),
            "worker_id": worker["id"],
            "event_type": "S-2500",
            "status": random.choice(["PENDING", "SIGNED", "SENT", "PROCESSED"]),
            "xml_content": None,  # Will be generated by the application
            "signed_xml_content": None,
            "protocol_number": None,
            "created_at": datetime.now() - timedelta(days=random.randint(1, 30)),
            "updated_at": datetime.now(),
            "event_data": {
                "worker_cpf": worker["cpf"],
                "worker_name": worker["nome"],
                "lawsuit_number": worker["labor_lawsuit"]["nr_proc_trab"],
                "decision_date": worker["labor_lawsuit"]["dt_decisao"],
                "amount_due": worker["labor_lawsuit"]["valor_devido"]
            }
        }
        
        # Set protocol number for processed events
        if event_s2500["status"] in ["SENT", "PROCESSED"]:
            event_s2500["protocol_number"] = f"1.{random.randint(1000000, 9999999)}.{random.randint(1000000000, 9999999999)}.{random.randint(1, 99)}"
        
        events.append(event_s2500)
        
        # Generate S-2501 event (Tax Information) for workers with tax data
        if "tax_information" in worker:
            event_s2501 = {
                "id": str(uuid.uuid4()),
                "worker_id": worker["id"],
                "event_type": "S-2501",
                "status": random.choice(["PENDING", "SIGNED", "SENT", "PROCESSED"]),
                "xml_content": None,
                "signed_xml_content": None,
                "protocol_number": None,
                "created_at": datetime.now() - timedelta(days=random.randint(1, 25)),
                "updated_at": datetime.now(),
                "event_data": {
                    "worker_cpf": worker["cpf"],
                    "worker_name": worker["nome"],
                    "base_year": worker["tax_information"]["ano_base"],
                    "calculation_base": worker["tax_information"]["valor_base_calculo"],
                    "tax_due": worker["tax_information"]["valor_imposto_devido"]
                }
            }
            
            if event_s2501["status"] in ["SENT", "PROCESSED"]:
                event_s2501["protocol_number"] = f"1.{random.randint(1000000, 9999999)}.{random.randint(1000000000, 9999999999)}.{random.randint(1, 99)}"
            
            events.append(event_s2501)
    
    return events

def generate_batches_data(events, db):
    """Generate batch data from events"""
    batches = []
    
    # Group events by status
    signed_events = [e for e in events if e["status"] in ["SIGNED", "SENT", "PROCESSED"]]
    
    if not signed_events:
        print("ℹ️  No signed events found for batch creation")
        return batches
    
    # Create batches of random sizes
    batch_size = 10
    for i in range(0, len(signed_events), batch_size):
        batch_events = signed_events[i:i + batch_size]
        
        batch_status = random.choice(["CREATED", "SENT", "PROCESSED", "ERROR"])
        
        batch = {
            "id": str(uuid.uuid4()),
            "status": batch_status,
            "event_ids": [event["id"] for event in batch_events],
            "xml_content": None,  # Would contain the batch XML
            "protocol_number": None,
            "created_at": datetime.now() - timedelta(days=random.randint(1, 20)),
            "updated_at": datetime.now(),
            "event_count": len(batch_events),
            "transmission_id": f"ID{random.randint(1000000000, 9999999999)}{random.randint(100000, 999999)}"
        }
        
        if batch_status in ["SENT", "PROCESSED"]:
            batch["protocol_number"] = f"1.{random.randint(1000000, 9999999)}.{random.randint(1000000000, 9999999999)}.{random.randint(1, 99)}"
        
        batches.append(batch)
    
    return batches

def generate_cpf_queries_data(workers, db):
    """Generate CPF query data for testing"""
    queries = []
    
    # Create queries for some workers
    sample_workers = random.sample(workers, min(20, len(workers)))
    
    for worker in sample_workers:
        query = {
            "id": str(uuid.uuid4()),
            "cpf": worker["cpf"],
            "query_date": datetime.now() - timedelta(days=random.randint(1, 15)),
            "status": random.choice(["SUCCESS", "NOT_FOUND", "ERROR"]),
            "response_data": None,
            "created_at": datetime.now() - timedelta(days=random.randint(1, 15)),
            "updated_at": datetime.now()
        }
        
        if query["status"] == "SUCCESS":
            query["response_data"] = {
                "cpf": worker["cpf"],
                "nome": worker["nome"],
                "data_nascimento": worker["data_nascimento"],
                "situacao_cadastral": "ATIVO",
                "vinculos_empregatícios": [
                    {
                        "cnpj": f"{random.randint(10000000, 99999999):08d}000{random.randint(100, 199)}",
                        "razao_social": f"Empresa {random.choice(['Alpha', 'Beta', 'Gamma', 'Delta'])} Ltda",
                        "data_admissao": (datetime.now() - timedelta(days=random.randint(30, 1000))).strftime("%Y-%m-%d"),
                        "situacao": random.choice(["ATIVO", "DESLIGADO"]),
                        "cargo": random.choice(["Analista", "Assistente", "Coordenador", "Gerente", "Diretor"]),
                        "salario": round(random.uniform(2000.0, 25000.0), 2)
                    }
                ],
                "processos_trabalhistas": []
            }
            
            # Add labor lawsuit to query response if worker has one
            if "labor_lawsuit" in worker:
                query["response_data"]["processos_trabalhistas"].append({
                    "numero_processo": worker["labor_lawsuit"]["nr_proc_trab"],
                    "data_decisao": worker["labor_lawsuit"]["dt_decisao"],
                    "valor_devido": worker["labor_lawsuit"]["valor_devido"],
                    "situacao": random.choice(["EM_ANDAMENTO", "FINALIZADO", "RECURSO"])
                })
        
        elif query["status"] == "NOT_FOUND":
            query["response_data"] = {
                "cpf": worker["cpf"],
                "message": "CPF não encontrado nos registros do eSocial"
            }
        
        else:  # ERROR
            query["response_data"] = {
                "cpf": worker["cpf"],
                "error": "Erro na consulta ao webservice",
                "error_code": random.choice(["TIMEOUT", "SERVICE_UNAVAILABLE", "INVALID_CREDENTIALS"])
            }
        
        queries.append(query)
    
    return queries

def insert_data(db, collection_name, data):
    """Insert data into MongoDB collection"""
    if not data:
        print(f"⚠️  No data to insert into {collection_name}")
        return
    
    try:
        result = db[collection_name].insert_many(data)
        print(f"✓ Inserted {len(result.inserted_ids)} documents into {collection_name}")
    except Exception as e:
        print(f"❌ Error inserting data into {collection_name}: {e}")

def create_indexes(db):
    """Create database indexes for better performance"""
    print("🔍 Creating database indexes...")
    
    # Workers indexes
    try:
        db.workers.create_index([("cpf", 1)], unique=True)
        db.workers.create_index([("email", 1)])
        db.workers.create_index([("created_at", 1)])
        print("✓ Created workers indexes")
    except Exception as e:
        print(f"⚠️  Workers indexes: {e}")
    
    # Events indexes
    try:
        db.events.create_index([("worker_id", 1)])
        db.events.create_index([("event_type", 1)])
        db.events.create_index([("status", 1)])
        db.events.create_index([("created_at", 1)])
        db.events.create_index([("protocol_number", 1)])
        print("✓ Created events indexes")
    except Exception as e:
        print(f"⚠️  Events indexes: {e}")
    
    # Batches indexes
    try:
        db.batches.create_index([("status", 1)])
        db.batches.create_index([("created_at", 1)])
        db.batches.create_index([("protocol_number", 1)])
        print("✓ Created batches indexes")
    except Exception as e:
        print(f"⚠️  Batches indexes: {e}")
    
    # Queries indexes
    try:
        db.queries.create_index([("cpf", 1)])
        db.queries.create_index([("query_date", 1)])
        db.queries.create_index([("status", 1)])
        print("✓ Created queries indexes")
    except Exception as e:
        print(f"⚠️  Queries indexes: {e}")

def print_summary(db):
    """Print summary of inserted data"""
    print("\n" + "="*60)
    print("📊 DATABASE SEEDING SUMMARY")
    print("="*60)
    
    # Count documents in each collection
    workers_count = db.workers.count_documents({})
    events_count = db.events.count_documents({})
    batches_count = db.batches.count_documents({})
    queries_count = db.queries.count_documents({})
    
    print(f"👥 Workers: {workers_count}")
    print(f"📄 Events: {events_count}")
    print(f"📦 Batches: {batches_count}")
    print(f"🔍 Queries: {queries_count}")
    
    # Event status breakdown
    print(f"\n📊 Event Status Breakdown:")
    for status in ["PENDING", "SIGNED", "SENT", "PROCESSED"]:
        count = db.events.count_documents({"status": status})
        print(f"   {status}: {count}")
    
    # Event type breakdown
    print(f"\n📋 Event Type Breakdown:")
    for event_type in ["S-2500", "S-2501"]:
        count = db.events.count_documents({"event_type": event_type})
        print(f"   {event_type}: {count}")
    
    # Workers with lawsuits
    workers_with_lawsuits = db.workers.count_documents({"labor_lawsuit": {"$exists": True}})
    print(f"\n⚖️  Workers with Labor Lawsuits: {workers_with_lawsuits}")
    
    # Sample CPFs for testing
    print(f"\n🧪 Sample CPFs for Testing:")
    sample_workers = list(db.workers.find({}, {"cpf": 1, "nome": 1}).limit(5))
    for worker in sample_workers:
        print(f"   {worker['cpf']} - {worker['nome']}")
    
    print("\n✅ Database seeding completed successfully!")
    print("🌐 You can now access the application at http://localhost:3000")

def main():
    """Main seeding function"""
    print("🌱 eSocial Integration System - Database Seeder")
    print("=" * 50)
    
    # Connect to database
    db = connect_to_database()
    
    # Ask user if they want to clear existing data
    response = input("\n⚠️  Do you want to clear existing data? (y/N): ").strip().lower()
    if response in ['y', 'yes']:
        clear_existing_data(db)
    
    print("\n🏗️  Generating dummy data...")
    
    # Generate data
    workers = generate_worker_data()
    print(f"✓ Generated {len(workers)} workers")
    
    # Insert workers first
    insert_data(db, "workers", workers)
    
    # Generate and insert events
    events = generate_events_data(workers, db)
    print(f"✓ Generated {len(events)} events")
    insert_data(db, "events", events)
    
    # Generate and insert batches
    batches = generate_batches_data(events, db)
    print(f"✓ Generated {len(batches)} batches")
    insert_data(db, "batches", batches)
    
    # Generate and insert queries
    queries = generate_cpf_queries_data(workers, db)
    print(f"✓ Generated {len(queries)} CPF queries")
    insert_data(db, "queries", queries)
    
    # Create indexes
    create_indexes(db)
    
    # Print summary
    print_summary(db)

if __name__ == "__main__":
    main()