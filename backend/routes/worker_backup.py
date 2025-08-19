from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from datetime import datetime
import uuid
import pymongo
from bson import ObjectId

from schemas.worker import (
    WorkerCreateSchema, WorkerUpdateSchema, WorkerResponseSchema,
    EventCreateSchema, EventResponseSchema, BatchCreateSchema, BatchResponseSchema,
    CPFQuerySchema, CPFQueryResponseSchema, DashboardResponseSchema,
    SystemStatsSchema, ServiceStatusSchema, ErrorResponseSchema, SuccessResponseSchema
)
from services.xml_generator import XMLGenerator
from services.xml_signer import ESocialXMLSigner
from services.esocial_client import EsocialClient
import os

router = APIRouter(prefix="/api", tags=["eSocial Integration"])

# MongoDB connection
def get_database():
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017/esocial_db')
    client = pymongo.MongoClient(mongo_url)
    db_name = mongo_url.split('/')[-1]
    return client[db_name]

# Worker Management Routes
@router.get("/workers", response_model=List[WorkerResponseSchema])
async def get_workers(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = Query(None, description="Search by name or CPF"),
    has_lawsuit: Optional[bool] = Query(None, description="Filter by lawsuit status")
):
    """Get list of workers with optional filtering"""
    try:
        db = get_database()
        
        # Build query
        query = {}
        if search:
            query["$or"] = [
                {"nome": {"$regex": search, "$options": "i"}},
                {"cpf": {"$regex": search}}
            ]
        
        if has_lawsuit is not None:
            if has_lawsuit:
                query["labor_lawsuit"] = {"$exists": True}
            else:
                query["labor_lawsuit"] = {"$exists": False}
        
        # Execute query
        workers = list(db.workers.find(query).skip(skip).limit(limit))
        
        # Convert ObjectId to string if present
        for worker in workers:
            if "_id" in worker:
                del worker["_id"]
        
        return workers
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching workers: {str(e)}")

@router.get("/workers/{worker_id}", response_model=WorkerResponseSchema)
async def get_worker(worker_id: str):
    """Get worker by ID"""
    try:
        db = get_database()
        worker = db.workers.find_one({"id": worker_id})
        
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        if "_id" in worker:
            del worker["_id"]
            
        return worker
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching worker: {str(e)}")

@router.post("/workers", response_model=WorkerResponseSchema)
async def create_worker(worker_data: WorkerCreateSchema):
    """Create new worker"""
    try:
        db = get_database()
        
        # Check if CPF already exists
        existing = db.workers.find_one({"cpf": worker_data.cpf})
        if existing:
            raise HTTPException(status_code=400, detail="CPF already exists")
        
        # Create worker document
        worker_dict = worker_data.dict()
        worker_dict["id"] = str(uuid.uuid4())
        worker_dict["created_at"] = datetime.now()
        worker_dict["updated_at"] = datetime.now()
        
        # Insert into database
        result = db.workers.insert_one(worker_dict)
        
        if "_id" in worker_dict:
            del worker_dict["_id"]
            
        return worker_dict
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating worker: {str(e)}")

@router.put("/workers/{worker_id}", response_model=WorkerResponseSchema)
async def update_worker(worker_id: str, worker_data: WorkerUpdateSchema):
    """Update worker"""
    try:
        db = get_database()
        
        # Check if worker exists
        existing = db.workers.find_one({"id": worker_id})
        if not existing:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Prepare update data
        update_data = {k: v for k, v in worker_data.dict().items() if v is not None}
        update_data["updated_at"] = datetime.now()
        
        # Update worker
        result = db.workers.update_one(
            {"id": worker_id},
            {"$set": update_data}
        )
        
        # Return updated worker
        updated_worker = db.workers.find_one({"id": worker_id})
        if "_id" in updated_worker:
            del updated_worker["_id"]
            
        return updated_worker
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating worker: {str(e)}")

@router.delete("/workers/{worker_id}", response_model=SuccessResponseSchema)
async def delete_worker(worker_id: str):
    """Delete worker"""
    try:
        db = get_database()
        
        # Check if worker exists
        existing = db.workers.find_one({"id": worker_id})
        if not existing:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Delete worker
        result = db.workers.delete_one({"id": worker_id})
        
        # Also delete related events
        db.events.delete_many({"worker_id": worker_id})
        
        return SuccessResponseSchema(
            message="Worker deleted successfully",
            data={"deleted_worker_id": worker_id}
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting worker: {str(e)}")

# Event Management Routes
@router.get("/events", response_model=List[EventResponseSchema])
async def get_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    event_type: Optional[str] = Query(None, pattern=r'^S-25(00|01)$'),
    status: Optional[str] = Query(None),
    worker_id: Optional[str] = Query(None)
):
    """Get list of events with optional filtering"""
    try:
        db = get_database()
        
        # Build query
        query = {}
        if event_type:
            query["event_type"] = event_type
        if status:
            query["status"] = status
        if worker_id:
            query["worker_id"] = worker_id
        
        # Execute query
        events = list(db.events.find(query).skip(skip).limit(limit).sort("created_at", -1))
        
        # Convert ObjectId to string if present
        for event in events:
            if "_id" in event:
                del event["_id"]
        
        return events
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching events: {str(e)}")

@router.post("/events/generate", response_model=EventResponseSchema)
async def generate_event(event_data: EventCreateSchema):
    """Generate eSocial event for worker"""
    try:
        db = get_database()
        
        # Get worker data
        worker = db.workers.find_one({"id": event_data.worker_id})
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Validate event type requirements
        if event_data.event_type == "S-2500" and "labor_lawsuit" not in worker:
            raise HTTPException(status_code=400, detail="Worker must have labor lawsuit data for S-2500 event")
        
        if event_data.event_type == "S-2501" and "tax_information" not in worker:
            raise HTTPException(status_code=400, detail="Worker must have tax information for S-2501 event")
        
        # Prepare event data
        event_dict = {
            "id": str(uuid.uuid4()),
            "worker_id": event_data.worker_id,
            "event_type": event_data.event_type,
            "status": "PENDING",
            "xml_content": None,
            "signed_xml_content": None,
            "protocol_number": None,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "event_data": {
                "worker_cpf": worker["cpf"],
                "worker_name": worker["nome"]
            }
        }
        
        # Add specific event data based on type
        if event_data.event_type == "S-2500":
            lawsuit = worker["labor_lawsuit"]
            event_dict["event_data"].update({
                "lawsuit_number": lawsuit["nr_proc_trab"],
                "decision_date": lawsuit["dt_decisao"],
                "amount_due": lawsuit["valor_devido"]
            })
        
        elif event_data.event_type == "S-2501":
            tax_info = worker["tax_information"]
            event_dict["event_data"].update({
                "base_year": tax_info["ano_base"],
                "calculation_base": tax_info["valor_base_calculo"],
                "tax_due": tax_info["valor_imposto_devido"]
            })
        
        # Generate XML content
        xml_generator = XMLGenerator()
        xml_content = xml_generator.generate_xml(event_data.event_type, worker, event_dict["event_data"])
        event_dict["xml_content"] = xml_content
        
        # Insert event
        result = db.events.insert_one(event_dict)
        
        if "_id" in event_dict:
            del event_dict["_id"]
            
        return event_dict
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating event: {str(e)}")

@router.post("/events/{event_id}/sign", response_model=EventResponseSchema)
async def sign_event(event_id: str):
    """Sign event with mock certificate"""
    try:
        db = get_database()
        
        # Get event
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        if event["status"] != "PENDING":
            raise HTTPException(status_code=400, detail="Only pending events can be signed")
        
        if not event.get("xml_content"):
            raise HTTPException(status_code=400, detail="Event has no XML content to sign")
        
        # Sign XML
        xml_signer = ESocialXMLSigner()
        signed_xml = xml_signer.sign_xml(event["xml_content"])
        
        # Update event
        update_data = {
            "signed_xml_content": signed_xml,
            "status": "SIGNED",
            "updated_at": datetime.now()
        }
        
        db.events.update_one({"id": event_id}, {"$set": update_data})
        
        # Return updated event
        updated_event = db.events.find_one({"id": event_id})
        if "_id" in updated_event:
            del updated_event["_id"]
            
        return updated_event
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error signing event: {str(e)}")

@router.get("/events/{event_id}/xml")
async def get_event_xml(event_id: str, signed: bool = Query(False)):
    """Get event XML content"""
    try:
        db = get_database()
        
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        xml_content = event.get("signed_xml_content") if signed else event.get("xml_content")
        
        if not xml_content:
            raise HTTPException(status_code=404, detail="XML content not found")
        
        return {"xml_content": xml_content}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching XML: {str(e)}")

# Batch Management Routes
@router.get("/batches", response_model=List[BatchResponseSchema])
async def get_batches(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[str] = Query(None)
):
    """Get list of batches"""
    try:
        db = get_database()
        
        query = {}
        if status:
            query["status"] = status
        
        batches = list(db.batches.find(query).skip(skip).limit(limit).sort("created_at", -1))
        
        for batch in batches:
            if "_id" in batch:
                del batch["_id"]
        
        return batches
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching batches: {str(e)}")

@router.post("/batches", response_model=BatchResponseSchema)
async def create_batch(batch_data: BatchCreateSchema):
    """Create new batch from signed events"""
    try:
        db = get_database()
        
        # Validate all events exist and are signed
        events = list(db.events.find({"id": {"$in": batch_data.event_ids}}))
        
        if len(events) != len(batch_data.event_ids):
            raise HTTPException(status_code=400, detail="Some events not found")
        
        unsigned_events = [e for e in events if e["status"] != "SIGNED"]
        if unsigned_events:
            raise HTTPException(status_code=400, detail="All events must be signed before batching")
        
        # Create batch
        batch_dict = {
            "id": str(uuid.uuid4()),
            "status": "CREATED",
            "event_ids": batch_data.event_ids,
            "event_count": len(batch_data.event_ids),
            "xml_content": None,
            "protocol_number": None,
            "transmission_id": f"ID{uuid.uuid4().hex[:16].upper()}",
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # Insert batch
        result = db.batches.insert_one(batch_dict)
        
        # Update events status
        db.events.update_many(
            {"id": {"$in": batch_data.event_ids}},
            {"$set": {"status": "BATCHED", "updated_at": datetime.now()}}
        )
        
        if "_id" in batch_dict:
            del batch_dict["_id"]
            
        return batch_dict
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating batch: {str(e)}")

@router.post("/batches/{batch_id}/send", response_model=BatchResponseSchema)
async def send_batch(batch_id: str):
    """Send batch to eSocial"""
    try:
        db = get_database()
        
        batch = db.batches.find_one({"id": batch_id})
        if not batch:
            raise HTTPException(status_code=404, detail="Batch not found")
        
        if batch["status"] != "CREATED":
            raise HTTPException(status_code=400, detail="Only created batches can be sent")
        
        # Simulate eSocial sending
        esocial_client = EsocialClient()
        protocol_number = esocial_client.send_batch(batch)
        
        # Update batch
        update_data = {
            "status": "SENT",
            "protocol_number": protocol_number,
            "updated_at": datetime.now()
        }
        
        db.batches.update_one({"id": batch_id}, {"$set": update_data})
        
        # Update events status
        db.events.update_many(
            {"id": {"$in": batch["event_ids"]}},
            {"$set": {"status": "SENT", "protocol_number": protocol_number, "updated_at": datetime.now()}}
        )
        
        # Return updated batch
        updated_batch = db.batches.find_one({"id": batch_id})
        if "_id" in updated_batch:
            del updated_batch["_id"]
            
        return updated_batch
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending batch: {str(e)}")

# CPF Query Routes
@router.post("/query/cpf", response_model=CPFQueryResponseSchema)
async def query_cpf(query_data: CPFQuerySchema):
    """Query CPF information from eSocial"""
    try:
        db = get_database()
        
        # Mock CPF responses based on our test data
        mock_responses = get_mock_cpf_responses()
        
        query_dict = {
            "id": str(uuid.uuid4()),
            "cpf": query_data.cpf,
            "query_date": datetime.now(),
            "status": "SUCCESS",
            "response_data": None,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # Determine response based on CPF
        if query_data.cpf in mock_responses["success"]:
            query_dict["status"] = "SUCCESS"
            query_dict["response_data"] = mock_responses["success"][query_data.cpf]
        elif query_data.cpf in mock_responses["not_found"]:
            query_dict["status"] = "NOT_FOUND"
            query_dict["response_data"] = mock_responses["not_found"][query_data.cpf]
        elif query_data.cpf in mock_responses["error"]:
            query_dict["status"] = "ERROR"
            query_dict["response_data"] = mock_responses["error"][query_data.cpf]
        else:
            # Check if CPF exists in our database
            worker = db.workers.find_one({"cpf": query_data.cpf})
            if worker:
                query_dict["status"] = "SUCCESS"
                query_dict["response_data"] = generate_worker_cpf_response(worker)
            else:
                query_dict["status"] = "NOT_FOUND"
                query_dict["response_data"] = {
                    "cpf": query_data.cpf,
                    "message": "CPF não encontrado nos registros do eSocial",
                    "codigo_retorno": "404",
                    "data_consulta": datetime.now().isoformat()
                }
        
        # Save query to database
        result = db.queries.insert_one(query_dict)
        
        if "_id" in query_dict:
            del query_dict["_id"]
            
        return query_dict
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying CPF: {str(e)}")

@router.get("/queries", response_model=List[CPFQueryResponseSchema])
async def get_queries(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[str] = Query(None)
):
    """Get CPF query history"""
    try:
        db = get_database()
        
        query = {}
        if status:
            query["status"] = status
        
        queries = list(db.queries.find(query).skip(skip).limit(limit).sort("created_at", -1))
        
        for query_item in queries:
            if "_id" in query_item:
                del query_item["_id"]
        
        return queries
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching queries: {str(e)}")

# Dashboard Routes
@router.get("/dashboard", response_model=DashboardResponseSchema)
async def get_dashboard():
    """Get dashboard statistics and system status"""
    try:
        db = get_database()
        
        # Get counts
        workers_count = db.workers.count_documents({})
        events_count = db.events.count_documents({})
        batches_count = db.batches.count_documents({})
        queries_count = db.queries.count_documents({})
        
        # Get recent events (last 5)
        recent_events = list(db.events.find({}).sort("created_at", -1).limit(5))
        for event in recent_events:
            if "_id" in event:
                del event["_id"]
        
        # Get recent queries (last 5)
        recent_queries = list(db.queries.find({}).sort("created_at", -1).limit(5))
        for query in recent_queries:
            if "_id" in query:
                del query["_id"]
        
        # Check service status
        services = ServiceStatusSchema(
            database=True,  # If we got here, database is working
            xml_generator=True,
            xml_signer=True,
            esocial_client=True
        )
        
        stats = SystemStatsSchema(
            workers_count=workers_count,
            events_count=events_count,
            batches_count=batches_count,
            queries_count=queries_count,
            recent_events=recent_events,
            recent_queries=recent_queries
        )
        
        return DashboardResponseSchema(
            stats=stats,
            services=services,
            last_updated=datetime.now()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard data: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        db = get_database()
        # Test database connection
        db.workers.find_one()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "database": True,
                "api": True
            }
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")

# Helper functions
def get_mock_cpf_responses():
    """Get mock CPF responses for testing"""
    return {
        "success": {
            "12345678901": {
                "cpf": "12345678901",
                "nome": "João Silva Santos",
                "data_nascimento": "1985-03-15",
                "situacao_cadastral": "ATIVO",
                "vinculos_empregatícios": [
                    {
                        "cnpj": "12345678000195",
                        "razao_social": "Empresa ABC Ltda",
                        "data_admissao": "2020-01-15",
                        "data_desligamento": None,
                        "situacao": "ATIVO",
                        "cargo": "Analista de Sistemas",
                        "salario": 8500.00,
                        "jornada_trabalho": "40 horas semanais"
                    }
                ],
                "processos_trabalhistas": [
                    {
                        "numero_processo": "0001234-12.2023.5.02.0001",
                        "data_decisao": "2023-06-15",
                        "valor_devido": 15000.00,
                        "situacao": "FINALIZADO",
                        "tribunal": "TRT 2ª Região",
                        "instancia": "1ª Instância"
                    }
                ],
                "informacoes_tributarias": {
                    "ano_base": "2023",
                    "valor_base_calculo": 95000.00,
                    "valor_imposto_devido": 8500.00,
                    "situacao_regularidade": "REGULAR"
                }
            },
            "98765432109": {
                "cpf": "98765432109",
                "nome": "Maria Oliveira Costa",
                "data_nascimento": "1990-08-22",
                "situacao_cadastral": "ATIVO",
                "vinculos_empregatícios": [
                    {
                        "cnpj": "98765432000187",
                        "razao_social": "Tecnologia XYZ S.A.",
                        "data_admissao": "2019-03-10",
                        "data_desligamento": "2023-12-31",
                        "situacao": "DESLIGADO",
                        "cargo": "Coordenadora de Projetos",
                        "salario": 12000.00,
                        "jornada_trabalho": "44 horas semanais"
                    },
                    {
                        "cnpj": "11223344000156",
                        "razao_social": "Inovação Digital Ltda",
                        "data_admissao": "2024-01-15",
                        "data_desligamento": None,
                        "situacao": "ATIVO",
                        "cargo": "Gerente de TI",
                        "salario": 15000.00,
                        "jornada_trabalho": "40 horas semanais"
                    }
                ],
                "processos_trabalhistas": [],
                "informacoes_tributarias": {
                    "ano_base": "2023",
                    "valor_base_calculo": 144000.00,
                    "valor_imposto_devido": 18500.00,
                    "situacao_regularidade": "REGULAR"
                }
            },
            "45678912345": {
                "cpf": "45678912345",
                "nome": "Carlos Eduardo Ferreira",
                "data_nascimento": "1978-12-05",
                "situacao_cadastral": "ATIVO",
                "vinculos_empregatícios": [
                    {
                        "cnpj": "55666777000123",
                        "razao_social": "Consultoria Empresarial Beta",
                        "data_admissao": "2015-05-20",
                        "data_desligamento": None,
                        "situacao": "ATIVO",
                        "cargo": "Consultor Sênior",
                        "salario": 18000.00,
                        "jornada_trabalho": "40 horas semanais"
                    }
                ],
                "processos_trabalhistas": [
                    {
                        "numero_processo": "0002345-23.2022.5.01.0003",
                        "data_decisao": "2022-11-30",
                        "valor_devido": 25000.00,
                        "situacao": "EM_ANDAMENTO",
                        "tribunal": "TRT 1ª Região",
                        "instancia": "2ª Instância"
                    }
                ],
                "informacoes_tributarias": {
                    "ano_base": "2023",
                    "valor_base_calculo": 216000.00,
                    "valor_imposto_devido": 35000.00,
                    "situacao_regularidade": "PENDENCIA",
                    "observacoes": "Parcelamento em andamento"
                }
            },
            "78912345678": {
                "cpf": "78912345678",
                "nome": "Ana Paula Rodrigues",
                "data_nascimento": "1992-04-18",
                "situacao_cadastral": "ATIVO",
                "vinculos_empregatícios": [
                    {
                        "cnpj": "99887766000145",
                        "razao_social": "Desenvolvimento Software Gamma",
                        "data_admissao": "2021-08-01",
                        "data_desligamento": None,
                        "situacao": "ATIVO",
                        "cargo": "Desenvolvedora Full Stack",
                        "salario": 9500.00,
                        "jornada_trabalho": "40 horas semanais"
                    }
                ],
                "processos_trabalhistas": [],
                "informacoes_tributarias": {
                    "ano_base": "2023",
                    "valor_base_calculo": 114000.00,
                    "valor_imposto_devido": 12000.00,
                    "situacao_regularidade": "REGULAR"
                }
            },
            "32165498732": {
                "cpf": "32165498732",
                "nome": "Roberto Almeida Lima",
                "data_nascimento": "1982-09-30",
                "situacao_cadastral": "ATIVO",
                "vinculos_empregatícios": [
                    {
                        "cnpj": "12398765000134",
                        "razao_social": "Indústria Metal Delta",
                        "data_admissao": "2010-02-15",
                        "data_desligamento": "2023-08-31",
                        "situacao": "DESLIGADO",
                        "cargo": "Supervisor de Produção",
                        "salario": 7800.00,
                        "jornada_trabalho": "44 horas semanais"
                    }
                ],
                "processos_trabalhistas": [
                    {
                        "numero_processo": "0003456-34.2023.5.03.0002",
                        "data_decisao": "2023-09-15",
                        "valor_devido": 35000.00,
                        "situacao": "FINALIZADO",
                        "tribunal": "TRT 3ª Região",
                        "instancia": "1ª Instância"
                    }
                ],
                "informacoes_tributarias": {
                    "ano_base": "2023",
                    "valor_base_calculo": 93600.00,
                    "valor_imposto_devido": 8200.00,
                    "situacao_regularidade": "REGULAR"
                }
            }
        },
        "not_found": {
            "11111111111": {
                "cpf": "11111111111",
                "message": "CPF não encontrado nos registros do eSocial",
                "codigo_retorno": "404",
                "data_consulta": datetime.now().isoformat()
            },
            "22222222222": {
                "cpf": "22222222222",
                "message": "CPF não possui vínculos empregatícios registrados",
                "codigo_retorno": "404",
                "data_consulta": datetime.now().isoformat()
            },
            "33333333333": {
                "cpf": "33333333333",
                "message": "CPF não localizado na base de dados",
                "codigo_retorno": "404",
                "data_consulta": datetime.now().isoformat()
            }
        },
        "error": {
            "00000000000": {
                "cpf": "00000000000",
                "error": "CPF inválido",
                "error_code": "INVALID_CPF",
                "message": "O CPF fornecido não possui formato válido",
                "data_consulta": datetime.now().isoformat()
            },
            "99999999999": {
                "cpf": "99999999999",
                "error": "Serviço temporariamente indisponível",
                "error_code": "SERVICE_UNAVAILABLE",
                "message": "O webservice do eSocial está temporariamente indisponível",
                "data_consulta": datetime.now().isoformat()
            },
            "88888888888": {
                "cpf": "88888888888",
                "error": "Timeout na consulta",
                "error_code": "TIMEOUT",
                "message": "Tempo limite excedido para consulta no eSocial",
                "data_consulta": datetime.now().isoformat()
            },
            "77777777777": {
                "cpf": "77777777777",
                "error": "Credenciais inválidas",
                "error_code": "INVALID_CREDENTIALS",
                "message": "As credenciais fornecidas para acesso ao eSocial são inválidas",
                "data_consulta": datetime.now().isoformat()
            }
        }
    }

def generate_worker_cpf_response(worker):
    """Generate CPF response from worker data"""
    response = {
        "cpf": worker["cpf"],
        "nome": worker["nome"],
        "data_nascimento": worker["data_nascimento"],
        "situacao_cadastral": "ATIVO",
        "vinculos_empregatícios": [
            {
                "cnpj": "12345678000195",
                "razao_social": "Empresa Exemplo Ltda",
                "data_admissao": "2020-01-01",
                "data_desligamento": None,
                "situacao": "ATIVO",
                "cargo": "Funcionário",
                "salario": 5000.00,
                "jornada_trabalho": "40 horas semanais"
            }
        ],
        "processos_trabalhistas": [],
        "informacoes_tributarias": {
            "ano_base": "2023",
            "valor_base_calculo": 60000.00,
            "valor_imposto_devido": 5000.00,
            "situacao_regularidade": "REGULAR"
        }
    }
    
    # Add lawsuit if exists
    if "labor_lawsuit" in worker:
        lawsuit = worker["labor_lawsuit"]
        response["processos_trabalhistas"].append({
            "numero_processo": lawsuit["nr_proc_trab"],
            "data_decisao": lawsuit["dt_decisao"],
            "valor_devido": lawsuit["valor_devido"],
            "situacao": "FINALIZADO",
            "tribunal": "TRT 2ª Região",
            "instancia": "1ª Instância"
        })
    
    return response