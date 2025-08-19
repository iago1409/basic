from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum
import uuid

class AddressType(str, Enum):
    BRASIL = "1"
    EXTERIOR = "2"

class GenderType(str, Enum):
    MASCULINO = "M"
    FEMININO = "F"

class MaritalStatusType(str, Enum):
    SOLTEIRO = "1"
    CASADO = "2"
    DIVORCIADO = "3"
    SEPARADO = "4"
    VIUVO = "5"

class EducationLevelType(str, Enum):
    FUNDAMENTAL_INCOMPLETO = "01"
    FUNDAMENTAL_COMPLETO = "02"
    MEDIO_INCOMPLETO = "03"
    MEDIO_COMPLETO = "04"
    SUPERIOR_INCOMPLETO = "05"
    SUPERIOR_COMPLETO = "06"
    POS_GRADUACAO = "07"

class WorkerAddress(BaseModel):
    tpLograd: str = Field(..., description="Tipo de logradouro")
    dscLograd: str = Field(..., description="Descrição do logradouro")
    nrLograd: str = Field(..., description="Número do logradouro")
    complemento: Optional[str] = Field(None, description="Complemento do logradouro")
    bairro: Optional[str] = Field(None, description="Bairro")
    cep: str = Field(..., description="CEP")
    codMunic: str = Field(..., description="Código do município")
    uf: str = Field(..., description="Sigla da UF")
    codPais: str = Field(default="105", description="Código do país")
    tpEnder: AddressType = Field(..., description="Tipo de endereço")

class WorkerDocument(BaseModel):
    tp_doc: str = Field(..., description="Tipo do documento")
    nr_doc: str = Field(..., description="Número do documento")
    orgao_emissor: Optional[str] = Field(None, description="Órgão emissor")
    dt_emissao: Optional[date] = Field(None, description="Data de emissão")
    dt_valid: Optional[date] = Field(None, description="Data de validade")

class WorkerContact(BaseModel):
    fonePrinc: Optional[str] = Field(None, description="Telefone principal")
    foneAlternat: Optional[str] = Field(None, description="Telefone alternativo")
    emailPrinc: Optional[str] = Field(None, description="Email principal")
    emailAlternat: Optional[str] = Field(None, description="Email alternativo")

class WorkerPersonalData(BaseModel):
    cpf: str = Field(..., description="CPF do trabalhador")
    nis: Optional[str] = Field(None, description="NIS - PIS/PASEP")
    nm_trab: str = Field(..., description="Nome do trabalhador")
    sexo: GenderType = Field(..., description="Sexo do trabalhador")
    raca_cor: str = Field(..., description="Raça/Cor")
    est_civ: MaritalStatusType = Field(..., description="Estado civil")
    grau_instr: EducationLevelType = Field(..., description="Grau de instrução")
    nm_soc: Optional[str] = Field(None, description="Nome social")
    dt_nascto: date = Field(..., description="Data de nascimento")
    cod_munic: str = Field(..., description="Código do município de nascimento")
    uf: str = Field(..., description="UF de nascimento")
    cod_pais: str = Field(default="105", description="Código do país de nascimento")
    mae: Optional[str] = Field(None, description="Nome da mãe")
    pai: Optional[str] = Field(None, description="Nome do pai")

class WorkerEmploymentData(BaseModel):
    cod_cargo: str = Field(..., description="Código do cargo")
    cod_funcao: Optional[str] = Field(None, description="Código da função")
    cod_lotacao: str = Field(..., description="Código da lotação tributária")
    tp_regime_trab: str = Field(..., description="Tipo de regime trabalhista")
    dt_ini_exerc: date = Field(..., description="Data de início do exercício")
    vr_salario: float = Field(..., description="Valor do salário")
    und_sal_fixo: str = Field(..., description="Unidade de salário fixo")
    dsc_sal_var: Optional[str] = Field(None, description="Descrição do salário variável")

class LaborLawsuitData(BaseModel):
    """S-2500 - Processo Trabalhista"""
    tp_trib: str = Field(..., description="Tipo de tribunal")
    nr_proc_trab: str = Field(..., description="Número do processo trabalhista")
    dt_sent: date = Field(..., description="Data da sentença")
    uf_vara_trab: str = Field(..., description="UF da vara trabalhista")
    cod_munic_vara_trab: str = Field(..., description="Código do município da vara trabalhista")
    id_vara_trab: str = Field(..., description="Identificador da vara trabalhista")

class LaborLawsuitTaxData(BaseModel):
    """S-2501 - Informações de Tributos Decorrentes de Processo Trabalhista"""
    per_ref: str = Field(..., description="Período de referência")
    ind_ret: str = Field(..., description="Indicativo de retenção")
    vr_cs_seg_empregado: Optional[float] = Field(None, description="Valor da contribuição previdenciária do empregado")
    vr_cs_seg_empregador: Optional[float] = Field(None, description="Valor da contribuição previdenciária do empregador")
    vr_desc_cp: Optional[float] = Field(None, description="Valor descontado de contribuição previdenciária")
    vr_cp_calc: Optional[float] = Field(None, description="Valor da contribuição previdenciária calculada")
    vr_desc_ir: Optional[float] = Field(None, description="Valor descontado de IRRF")
    vr_ir_calc: Optional[float] = Field(None, description="Valor do IRRF calculado")
    vr_fgts: Optional[float] = Field(None, description="Valor do FGTS")

class Worker(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="ID único do trabalhador")
    personal_data: WorkerPersonalData = Field(..., description="Dados pessoais do trabalhador")
    address: WorkerAddress = Field(..., description="Endereço do trabalhador")
    documents: List[WorkerDocument] = Field(default_factory=list, description="Documentos do trabalhador")
    contact: WorkerContact = Field(..., description="Dados de contato")
    employment_data: WorkerEmploymentData = Field(..., description="Dados do vínculo trabalhista")
    labor_lawsuit: Optional[LaborLawsuitData] = Field(None, description="Dados do processo trabalhista")
    labor_lawsuit_tax: Optional[LaborLawsuitTaxData] = Field(None, description="Dados dos tributos do processo trabalhista")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Data de criação")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Data de atualização")
    
    @validator('personal_data')
    def validate_cpf(cls, v):
        cpf = v.cpf.replace('.', '').replace('-', '')
        if len(cpf) != 11 or not cpf.isdigit():
            raise ValueError('CPF deve ter 11 dígitos')
        return v

class WorkerCreate(BaseModel):
    personal_data: WorkerPersonalData
    address: WorkerAddress
    documents: List[WorkerDocument] = Field(default_factory=list)
    contact: WorkerContact
    employment_data: WorkerEmploymentData
    labor_lawsuit: Optional[LaborLawsuitData] = None
    labor_lawsuit_tax: Optional[LaborLawsuitTaxData] = None

class WorkerUpdate(BaseModel):
    personal_data: Optional[WorkerPersonalData] = None
    address: Optional[WorkerAddress] = None
    documents: Optional[List[WorkerDocument]] = None
    contact: Optional[WorkerContact] = None
    employment_data: Optional[WorkerEmploymentData] = None
    labor_lawsuit: Optional[LaborLawsuitData] = None
    labor_lawsuit_tax: Optional[LaborLawsuitTaxData] = None