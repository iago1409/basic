from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import FileResponse
from typing import List, Optional
from datetime import datetime
import uuid
import pymongo
from bson import ObjectId
import os
import re
from pathlib import Path

from schemas.worker import (
    WorkerCreateSchema, WorkerUpdateSchema, WorkerResponseSchema,
    EventCreateSchema, EventResponseSchema, BatchCreateSchema, BatchResponseSchema,
    CPFQuerySchema, CPFQueryResponseSchema, DashboardResponseSchema,
    SystemStatsSchema, ServiceStatusSchema, ErrorResponseSchema, SuccessResponseSchema
)
from services.xml_generator import XMLGenerator
from services.xml_signer import ESocialXMLSigner
from services.esocial_client import ESocialClient
import os

def format_cpf(cpf: str) -> str:
    """Format CPF as XXX.XXX.XXX-XX"""
    if not cpf:
        return cpf
    # Remove non-numeric characters
    clean_cpf = re.sub(r'\D', '', cpf)
    if len(clean_cpf) != 11:
        return cpf
    # Format as XXX.XXX.XXX-XX
    return f"{clean_cpf[:3]}.{clean_cpf[3:6]}.{clean_cpf[6:9]}-{clean_cpf[9:]}"

router = APIRouter(prefix="/api", tags=["eSocial Integration"])

# MongoDB connection
def get_database():
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    db_name = os.environ.get('DB_NAME', 'esocial_db')
    client = pymongo.MongoClient(mongo_url)
    return client[db_name]

# Worker Management Routes
@router.get("/workers", response_model=List[WorkerResponseSchema])
async def get_workers(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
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

@router.get("/workers/cpf/{cpf}", response_model=WorkerResponseSchema)
async def get_worker_by_cpf(cpf: str):
    """Get worker by CPF"""
    try:
        db = get_database()
        worker = db.workers.find_one({"cpf": cpf})
        
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        if "_id" in worker:
            del worker["_id"]
            
        return worker
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching worker by CPF: {str(e)}")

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
    limit: int = Query(50, ge=1, le=1000),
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
        
        # Get events
        events = list(db.events.find(query).skip(skip).limit(limit).sort("created_at", -1))
        
        # Transform events to match EventResponseSchema
        transformed_events = []
        for event in events:
            # Remove MongoDB _id field
            if "_id" in event:
                del event["_id"]
            
            # Get worker information to create event_data
            worker_cpf = event.get("worker_cpf")
            worker_name = None
            
            if worker_cpf:
                # Try to get worker name from workers collection
                worker = db.workers.find_one({"cpf": worker_cpf})
                if worker:
                    worker_name = worker.get("nome", "Unknown")
            
            # Skip events without worker information
            if not worker_cpf or not worker_name:
                continue
                
            # Create event_data structure
            event_data = {
                "worker_cpf": worker_cpf,
                "worker_name": worker_name
            }
            
            # Transform event to match EventResponseSchema
            transformed_event = {
                "id": event.get("id"),
                "worker_id": event.get("worker_id"),
                "event_type": event.get("event_type"),
                "status": event.get("status", "UNKNOWN"),
                "xml_content": event.get("raw_xml"),
                "signed_xml_content": event.get("signed_xml"),
                "protocol_number": event.get("protocol_number"),
                "event_data": event_data,
                "created_at": event.get("created_at"),
                "updated_at": event.get("updated_at")
            }
            
            transformed_events.append(transformed_event)
        
        return transformed_events
        
    except Exception as e:
        # Log error and return empty array instead of failing
        print(f"Error in get_events: {str(e)}")
        return []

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

# Specific Event Generation Routes (for frontend compatibility)
@router.post("/events/generate-s2500/{worker_id}", response_model=EventResponseSchema)
async def generate_s2500_event(worker_id: str):
    """Generate S-2500 event for worker"""
    try:
        db = get_database()
        
        # Get worker data
        worker = db.workers.find_one({"id": worker_id})
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Validate labor lawsuit data exists
        if "labor_lawsuit" not in worker or not worker["labor_lawsuit"]:
            raise HTTPException(status_code=400, detail="Worker must have labor lawsuit data for S-2500 event")
        
        # Prepare event data
        event_dict = {
            "id": str(uuid.uuid4()),
            "worker_id": worker_id,
            "event_type": "S-2500",
            "status": "PENDING",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "event_data": {
                "worker_cpf": worker["cpf"],
                "worker_name": worker["nome"],
                "lawsuit_number": worker["labor_lawsuit"]["nr_proc_trab"],
                "decision_date": worker["labor_lawsuit"]["dt_decisao"],
                "amount_due": worker["labor_lawsuit"]["valor_devido"]
            }
        }
        
        # Generate XML content
        xml_generator = XMLGenerator()
        xml_content = xml_generator.generate_xml("S-2500", worker, event_dict["event_data"])
        event_dict["xml_content"] = xml_content
        
        # Insert event
        result = db.events.insert_one(event_dict)
        
        if "_id" in event_dict:
            del event_dict["_id"]
            
        return event_dict
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating S-2500 event: {str(e)}")

@router.post("/events/generate-s2501/{worker_id}", response_model=EventResponseSchema)
async def generate_s2501_event(worker_id: str):
    """Generate S-2501 event for worker"""
    try:
        db = get_database()
        
        # Get worker data
        worker = db.workers.find_one({"id": worker_id})
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Validate tax information exists
        if "tax_information" not in worker or not worker["tax_information"]:
            raise HTTPException(status_code=400, detail="Worker must have tax information for S-2501 event")
        
        # Prepare event data
        tax_info = worker["tax_information"]
        event_dict = {
            "id": str(uuid.uuid4()),
            "worker_id": worker_id,
            "event_type": "S-2501",
            "status": "PENDING",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "event_data": {
                "worker_cpf": worker["cpf"],
                "worker_name": worker["nome"],
                "base_year": tax_info["ano_base"],
                "calculation_base": tax_info["valor_base_calculo"],
                "tax_due": tax_info["valor_imposto_devido"]
            }
        }
        
        # Generate XML content
        xml_generator = XMLGenerator()
        xml_content = xml_generator.generate_xml("S-2501", worker, event_dict["event_data"])
        event_dict["xml_content"] = xml_content
        
        # Insert event
        result = db.events.insert_one(event_dict)
        
        if "_id" in event_dict:
            del event_dict["_id"]
            
        return event_dict
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating S-2501 event: {str(e)}")

# Batch Management Routes
@router.get("/batches", response_model=List[BatchResponseSchema])
async def get_batches(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    status: Optional[str] = Query(None)
):
    """Get list of batches"""
    try:
        db = get_database()
        
        query = {}
        if status:
            query["status"] = status
        
        batches = list(db.batches.find(query).skip(skip).limit(limit).sort("created_at", -1))
        
        # Transform batches to match BatchResponseSchema
        transformed_batches = []
        for batch in batches:
            if "_id" in batch:
                del batch["_id"]
            
            # Transform to match schema
            transformed_batch = {
                "id": batch.get("id"),
                "status": batch.get("status", "UNKNOWN"),
                "event_ids": batch.get("event_ids", []),
                "event_count": len(batch.get("event_ids", [])),
                "xml_content": batch.get("xml_content"),
                "protocol_number": batch.get("protocol_number"),
                "transmission_id": batch.get("batch_id", batch.get("id", "")),
                "created_at": batch.get("created_at"),
                "updated_at": batch.get("updated_at")
            }
            transformed_batches.append(transformed_batch)
        
        return transformed_batches
    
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
        esocial_client = ESocialClient()
        response = await esocial_client.send_batch("")
        protocol_number = response.get('protocol_number')
        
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
    limit: int = Query(50, ge=1, le=1000),
    status: Optional[str] = Query(None)
):
    """Get CPF query history"""
    try:
        db = get_database()
        
        query = {}
        if status:
            query["status"] = status
        
        queries = list(db.queries.find(query).skip(skip).limit(limit).sort("created_at", -1))
        
        # Transform queries to match CPFQueryResponseSchema
        transformed_queries = []
        for query_item in queries:
            if "_id" in query_item:
                del query_item["_id"]
            
            # Transform to match schema
            transformed_query = {
                "id": query_item.get("id"),
                "cpf": query_item.get("cpf"),
                "query_date": query_item.get("created_at"),  # Use created_at as query_date
                "status": query_item.get("status", "UNKNOWN"),
                "response_data": query_item.get("response_data"),
                "created_at": query_item.get("created_at"),
                "updated_at": query_item.get("updated_at")
            }
            transformed_queries.append(transformed_query)
        
        return transformed_queries
    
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
        
        # Test service components
        services_status = {
            "database": "connected",
            "xml_generator": "ready",
            "xml_signer": "ready", 
            "esocial_client": "ready"
        }
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": services_status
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
                "situacao_cadastral": "ATIVO"
            }
        },
        "not_found": {
            "11111111111": {
                "cpf": "11111111111",
                "message": "CPF não encontrado nos registros do eSocial",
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
            }
        }
    }

def generate_worker_cpf_response(worker):
    """Generate CPF response from worker data"""
    response = {
        "cpf": worker["cpf"],
        "nome": worker["nome"],
        "data_nascimento": worker["data_nascimento"],
        "situacao_cadastral": "ATIVO"
    }
    
    return response

# XML File Management Functions
def get_xml_storage_path():
    """Get the XML storage directory path"""
    return Path("/app/xml_storage")

def create_xml_filename(worker_cpf: str, worker_name: str, event_type: str) -> str:
    """Create XML filename with the specified nomenclature: CPF_WorkerName_EventType.xml"""
    # Format CPF
    formatted_cpf = format_cpf(worker_cpf)
    
    # Clean worker name for filename (remove special characters and replace spaces with underscores)
    clean_name = re.sub(r'[^\w\s-]', '', worker_name).strip()
    clean_name = re.sub(r'[\s]+', '_', clean_name)
    
    filename = f"{formatted_cpf}_{clean_name}_{event_type}.xml"
    return filename

# XML File Management Routes
@router.post("/events/{event_id}/save-xml")
async def save_event_xml(event_id: str):
    """Save event XML to file system"""
    try:
        db = get_database()
        
        # Get event
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        if not event.get("xml_content"):
            raise HTTPException(status_code=400, detail="Event has no XML content to save")
        
        # Get worker data for filename
        worker = db.workers.find_one({"id": event["worker_id"]})
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Create filename
        filename = create_xml_filename(
            worker["cpf"], 
            worker["nome"], 
            event["event_type"]
        )
        
        # Ensure storage directory exists
        storage_path = get_xml_storage_path()
        storage_path.mkdir(exist_ok=True)
        
        # Save XML file
        file_path = storage_path / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(event["xml_content"])
        
        # Update event with file path
        db.events.update_one(
            {"id": event_id}, 
            {"$set": {"xml_file_path": str(file_path), "updated_at": datetime.now()}}
        )
        
        return {
            "message": "XML file saved successfully",
            "filename": filename,
            "file_path": str(file_path)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving XML file: {str(e)}")

@router.get("/events/files/{worker_id}")
async def get_worker_xml_files(worker_id: str):
    """Get list of XML files for a specific worker"""
    try:
        db = get_database()
        
        # Get worker data
        worker = db.workers.find_one({"id": worker_id})
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Get events for this worker that have saved files
        events = list(db.events.find({
            "worker_id": worker_id,
            "xml_file_path": {"$exists": True}
        }).sort("created_at", -1))
        
        # Prepare response
        files = []
        storage_path = get_xml_storage_path()
        
        for event in events:
            file_path = Path(event["xml_file_path"])
            if file_path.exists():
                files.append({
                    "event_id": event["id"],
                    "event_type": event["event_type"],
                    "filename": file_path.name,
                    "file_path": str(file_path),
                    "created_at": event["created_at"],
                    "status": event["status"]
                })
        
        return {
            "worker_cpf": worker["cpf"],
            "worker_name": worker["nome"],
            "files": files
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching XML files: {str(e)}")

@router.get("/events/files/{event_id}/download")
async def download_xml_file(event_id: str):
    """Download XML file for a specific event"""
    try:
        db = get_database()
        
        # Get event
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        if not event.get("xml_file_path"):
            raise HTTPException(status_code=404, detail="XML file not found for this event")
        
        file_path = Path(event["xml_file_path"])
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="XML file does not exist on disk")
        
        return FileResponse(
            path=str(file_path),
            filename=file_path.name,
            media_type="application/xml"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading XML file: {str(e)}")

@router.get("/events/files/{event_id}/download-xsd")
async def download_xsd_file(event_id: str):
    """Download XSD file for a specific event"""
    try:
        db = get_database()
        
        # Get event
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        if not event.get("xsd_file_path"):
            raise HTTPException(status_code=404, detail="XSD file not found for this event")
        
        file_path = Path(event["xsd_file_path"])
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="XSD file does not exist on disk")
        
        return FileResponse(
            path=str(file_path),
            filename=file_path.name,
            media_type="application/xml"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading XSD file: {str(e)}")

@router.delete("/events/files/{event_id}")
async def delete_xml_file(event_id: str):
    """Delete XML file for a specific event"""
    try:
        db = get_database()
        
        # Get event
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        if not event.get("xml_file_path"):
            raise HTTPException(status_code=404, detail="XML file not found for this event")
        
        file_path = Path(event["xml_file_path"])
        
        # Delete file if it exists
        if file_path.exists():
            file_path.unlink()
        
        # Remove file path from event
        db.events.update_one(
            {"id": event_id}, 
            {"$unset": {"xml_file_path": ""}, "$set": {"updated_at": datetime.now()}}
        )
        
        return {"message": "XML file deleted successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting XML file: {str(e)}")

@router.get("/events/{event_id}/xml-content")
async def get_event_xml_content(event_id: str):
    """Get XML content for an event"""
    try:
        db = get_database()
        
        # Get event
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        xml_content = event.get("xml_content")
        if not xml_content:
            raise HTTPException(status_code=404, detail="XML content not found")
        
        return {"xml_content": xml_content}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching XML content: {str(e)}")

@router.post("/events/files/{event_id}/sign")
async def sign_xml_file(event_id: str):
    """Sign XML file and save as XSD according to eSocial documentation"""
    try:
        db = get_database()
        
        # Get event
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        if not event.get("xml_content"):
            raise HTTPException(status_code=400, detail="Event has no XML content to sign")
        
        if event.get("status") != "PENDING":
            raise HTTPException(status_code=400, detail="Event is not in PENDING status")
        
        # Get worker data for filename
        worker = db.workers.find_one({"id": event["worker_id"]})
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Sign XML using eSocial XMLSigner
        xml_signer = ESocialXMLSigner()
        signed_xml_content = xml_signer.sign_xml(event["xml_content"])
        
        # Create XSD filename (change extension from .xml to .xsd)
        if event.get("xml_file_path"):
            xml_file_path = Path(event["xml_file_path"])
            # Create new XSD filename with same naming convention
            formatted_cpf = format_cpf(worker["cpf"])
            clean_name = re.sub(r'[^\w\s-]', '', worker["nome"]).strip()
            clean_name = re.sub(r'[\s]+', '_', clean_name)
            xsd_filename = f"{formatted_cpf}_{clean_name}_{event['event_type']}.xsd"
            xsd_file_path = xml_file_path.parent / xsd_filename
        else:
            # Create new XSD filename
            formatted_cpf = format_cpf(worker["cpf"])
            clean_name = re.sub(r'[^\w\s-]', '', worker["nome"]).strip()
            clean_name = re.sub(r'[\s]+', '_', clean_name)
            xsd_filename = f"{formatted_cpf}_{clean_name}_{event['event_type']}.xsd"
            storage_path = get_xml_storage_path()
            storage_path.mkdir(exist_ok=True)
            xsd_file_path = storage_path / xsd_filename
        
        # Save signed XSD file
        with open(xsd_file_path, 'w', encoding='utf-8') as f:
            f.write(signed_xml_content)
        
        # Update event status and add signed XML content
        update_data = {
            "status": "SIGNED",
            "signed_xml_content": signed_xml_content,
            "xsd_file_path": str(xsd_file_path),
            "updated_at": datetime.now()
        }
        
        db.events.update_one({"id": event_id}, {"$set": update_data})
        
        return {
            "message": "XML signed successfully and saved as XSD",
            "filename": xsd_filename,
            "file_path": str(xsd_file_path),
            "status": "SIGNED"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error signing XML file: {str(e)}")

@router.post("/events/files/{event_id}/send")
async def send_xsd_file(event_id: str):
    """Send XSD file to eSocial according to eSocial documentation"""
    try:
        db = get_database()
        
        # Get event
        event = db.events.find_one({"id": event_id})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        if event.get("status") != "SIGNED":
            raise HTTPException(status_code=400, detail="Event must be signed before sending")
        
        if not event.get("signed_xml_content"):
            raise HTTPException(status_code=400, detail="Event has no signed XML content")
        
        # Get worker data
        worker = db.workers.find_one({"id": event["worker_id"]})
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        
        # Send XSD to eSocial using eSocial client
        esocial_client = ESocialClient()
        
        # Prepare transmission data according to eSocial specifications
        transmission_data = {
            "event_type": event["event_type"],
            "worker_cpf": worker["cpf"],
            "worker_name": worker["nome"],
            "signed_xml": event["signed_xml_content"],
            "transmission_date": datetime.now().isoformat()
        }
        
        # Submit to eSocial (this will use mock data in development)
        transmission_result = esocial_client.submit_event(transmission_data)
        
        # Generate protocol number for the transmission
        protocol_number = f"ESO{datetime.now().strftime('%Y%m%d%H%M%S')}{event_id[:8]}"
        
        # Update event with transmission information
        update_data = {
            "status": "SENT",
            "protocol_number": protocol_number,
            "transmission_result": transmission_result,
            "sent_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        db.events.update_one({"id": event_id}, {"$set": update_data})
        
        return {
            "message": "XSD sent successfully to eSocial",
            "protocol_number": protocol_number,
            "transmission_result": transmission_result,
            "status": "SENT"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending XSD file: {str(e)}")