from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
import uuid

class EventStatus(str, Enum):
    PENDING = "PENDING"
    SIGNED = "SIGNED"
    SENT = "SENT"
    PROCESSED = "PROCESSED"
    ERROR = "ERROR"
    REJECTED = "REJECTED"

class EventType(str, Enum):
    S_1000 = "S-1000"  # Informações do Empregador
    S_2500 = "S-2500"  # Processo Trabalhista
    S_2501 = "S-2501"  # Informações de Tributos Decorrentes de Processo Trabalhista
    S_3000 = "S-3000"  # Exclusão de Eventos
    S_3500 = "S-3500"  # Exclusão de Processo Trabalhista

class ESocialEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="ID único do evento")
    event_id: str = Field(..., description="ID do evento no padrão eSocial")
    event_type: EventType = Field(..., description="Tipo do evento")
    worker_id: Optional[str] = Field(None, description="ID do trabalhador relacionado")
    worker_cpf: Optional[str] = Field(None, description="CPF do trabalhador para consulta")
    raw_xml: str = Field(..., description="XML bruto do evento")
    signed_xml: Optional[str] = Field(None, description="XML assinado digitalmente")
    status: EventStatus = Field(default=EventStatus.PENDING, description="Status do evento")
    protocol_number: Optional[str] = Field(None, description="Número do protocolo de envio")
    receipt_number: Optional[str] = Field(None, description="Número do recibo")
    response_data: Optional[Dict[str, Any]] = Field(None, description="Dados da resposta do eSocial")
    error_message: Optional[str] = Field(None, description="Mensagem de erro")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Data de criação")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Data de atualização")
    sent_at: Optional[datetime] = Field(None, description="Data de envio")
    processed_at: Optional[datetime] = Field(None, description="Data de processamento")

class ESocialEventCreate(BaseModel):
    event_type: EventType
    worker_id: Optional[str] = None
    worker_cpf: Optional[str] = None
    raw_xml: str
    
class ESocialEventUpdate(BaseModel):
    status: Optional[EventStatus] = None
    signed_xml: Optional[str] = None
    protocol_number: Optional[str] = None
    receipt_number: Optional[str] = None
    response_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    sent_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None

class ESocialBatch(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="ID único do lote")
    batch_id: str = Field(..., description="ID do lote no padrão eSocial")
    event_ids: List[str] = Field(..., description="IDs dos eventos no lote")
    status: EventStatus = Field(default=EventStatus.PENDING, description="Status do lote")
    protocol_number: Optional[str] = Field(None, description="Número do protocolo de envio")
    response_data: Optional[Dict[str, Any]] = Field(None, description="Dados da resposta do eSocial")
    error_message: Optional[str] = Field(None, description="Mensagem de erro")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Data de criação")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Data de atualização")
    sent_at: Optional[datetime] = Field(None, description="Data de envio")
    processed_at: Optional[datetime] = Field(None, description="Data de processamento")

class ESocialQuery(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="ID único da consulta")
    query_type: str = Field(..., description="Tipo de consulta")
    cpf: str = Field(..., description="CPF para consulta")
    query_data: Dict[str, Any] = Field(..., description="Dados da consulta")
    response_data: Optional[Dict[str, Any]] = Field(None, description="Dados da resposta")
    status: str = Field(default="PENDING", description="Status da consulta")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Data de criação")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Data de atualização")