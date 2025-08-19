from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from decimal import Decimal

# Worker Schemas
class AddressSchema(BaseModel):
    logradouro: str
    bairro: str
    cidade: str
    uf: str
    cep: str

class LaborLawsuitSchema(BaseModel):
    nr_proc_trab: str
    dt_decisao: str
    valor_devido: float
    dt_nascimento: Optional[str] = None
    valor_remuneracao: Optional[float] = None
    ind_simples: Optional[str] = None

class TaxInformationSchema(BaseModel):
    ano_base: str
    valor_base_calculo: float
    valor_imposto_devido: float
    data_apuracao: str

class WorkerCreateSchema(BaseModel):
    nome: str = Field(..., min_length=1, max_length=100)
    cpf: str = Field(..., pattern=r'^\d{11}$')
    nis: Optional[str] = Field(None, pattern=r'^\d{11}$')
    email: str = Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')
    telefone: Optional[str] = None
    data_nascimento: str = Field(..., pattern=r'^\d{4}-\d{2}-\d{2}$')
    endereco: AddressSchema
    labor_lawsuit: Optional[LaborLawsuitSchema] = None
    tax_information: Optional[TaxInformationSchema] = None

class WorkerUpdateSchema(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=100)
    nis: Optional[str] = Field(None, pattern=r'^\d{11}$')
    email: Optional[str] = Field(None, pattern=r'^[^@]+@[^@]+\.[^@]+$')
    telefone: Optional[str] = None
    data_nascimento: Optional[str] = Field(None, pattern=r'^\d{4}-\d{2}-\d{2}$')
    endereco: Optional[AddressSchema] = None
    labor_lawsuit: Optional[LaborLawsuitSchema] = None
    tax_information: Optional[TaxInformationSchema] = None

class WorkerResponseSchema(BaseModel):
    id: str
    nome: str
    cpf: str
    nis: Optional[str] = None
    email: str
    telefone: Optional[str] = None
    data_nascimento: str
    endereco: AddressSchema
    labor_lawsuit: Optional[LaborLawsuitSchema] = None
    tax_information: Optional[TaxInformationSchema] = None
    created_at: datetime
    updated_at: datetime

# Event Schemas
class EventDataSchema(BaseModel):
    worker_cpf: str
    worker_name: str
    lawsuit_number: Optional[str] = None
    decision_date: Optional[str] = None
    amount_due: Optional[float] = None
    base_year: Optional[str] = None
    calculation_base: Optional[float] = None
    tax_due: Optional[float] = None

class EventCreateSchema(BaseModel):
    worker_id: str
    event_type: str = Field(..., pattern=r'^S-25(00|01)$')

class EventResponseSchema(BaseModel):
    id: str
    worker_id: str
    event_type: str
    status: str
    xml_content: Optional[str] = None
    signed_xml_content: Optional[str] = None
    protocol_number: Optional[str] = None
    event_data: EventDataSchema
    created_at: datetime
    updated_at: datetime

# Batch Schemas
class BatchCreateSchema(BaseModel):
    event_ids: List[str] = Field(..., min_items=1)

class BatchResponseSchema(BaseModel):
    id: str
    status: str
    event_ids: List[str]
    event_count: int
    xml_content: Optional[str] = None
    protocol_number: Optional[str] = None
    transmission_id: str
    created_at: datetime
    updated_at: datetime

# Query Schemas
class CPFQuerySchema(BaseModel):
    cpf: str = Field(..., pattern=r'^\d{11}$')

class EmploymentInfoSchema(BaseModel):
    cnpj: str
    razao_social: str
    data_admissao: str
    data_desligamento: Optional[str] = None
    situacao: str
    cargo: str
    salario: float
    jornada_trabalho: Optional[str] = None

class LawsuitInfoSchema(BaseModel):
    numero_processo: str
    data_decisao: str
    valor_devido: float
    situacao: str
    tribunal: Optional[str] = None
    instancia: Optional[str] = None

class TaxInfoSchema(BaseModel):
    ano_base: str
    valor_base_calculo: float
    valor_imposto_devido: float
    situacao_regularidade: str
    observacoes: Optional[str] = None

class CPFQuerySuccessResponseSchema(BaseModel):
    cpf: str
    nome: str
    data_nascimento: str
    situacao_cadastral: str
    vinculos_empregatícios: List[EmploymentInfoSchema]
    processos_trabalhistas: List[LawsuitInfoSchema]
    informacoes_tributarias: Optional[TaxInfoSchema] = None

class CPFQueryNotFoundResponseSchema(BaseModel):
    cpf: str
    message: str
    codigo_retorno: str
    data_consulta: datetime

class CPFQueryErrorResponseSchema(BaseModel):
    cpf: str
    error: str
    error_code: str
    message: str
    data_consulta: datetime

class CPFQueryResponseSchema(BaseModel):
    id: str
    cpf: str
    query_date: datetime
    status: str
    response_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

# Dashboard Schemas
class SystemStatsSchema(BaseModel):
    workers_count: int
    events_count: int
    batches_count: int
    queries_count: int
    recent_events: List[EventResponseSchema]
    recent_queries: List[CPFQueryResponseSchema]

class ServiceStatusSchema(BaseModel):
    database: bool
    xml_generator: bool
    xml_signer: bool
    esocial_client: bool

class DashboardResponseSchema(BaseModel):
    stats: SystemStatsSchema
    services: ServiceStatusSchema
    last_updated: datetime

# Error Schemas
class ErrorResponseSchema(BaseModel):
    detail: str
    error_code: Optional[str] = None
    timestamp: datetime

# Success Response Schema
class SuccessResponseSchema(BaseModel):
    message: str
    data: Optional[Dict[str, Any]] = None