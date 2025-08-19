import React from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import { 
  ArrowLeft, 
  Edit, 
  User, 
  Home, 
  FileText, 
  Phone, 
  Briefcase, 
  Gavel, 
  Calculator,
  MapPin,
  Calendar,
  DollarSign
} from 'lucide-react';
import { apiService } from '../utils/api';

const WorkerView = () => {
  const { id } = useParams();
  const navigate = useNavigate();

  const { data: workerData, isLoading, error } = useQuery(
    ['worker', id],
    () => apiService.getWorker(id),
    {
      enabled: !!id
    }
  );

  const worker = workerData?.data;

  const formatCPF = (cpf) => {
    return cpf.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
  };

  const formatPhone = (phone) => {
    if (!phone) return '';
    return phone.replace(/(\d{2})(\d{5})(\d{4})/, '($1) $2-$3');
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(value);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('pt-BR');
  };

  const getGenderLabel = (gender) => {
    return gender === 'M' ? 'Masculino' : 'Feminino';
  };

  const getMaritalStatusLabel = (status) => {
    const labels = {
      '1': 'Solteiro(a)',
      '2': 'Casado(a)',
      '3': 'Divorciado(a)',
      '4': 'Separado(a)',
      '5': 'Viúvo(a)'
    };
    return labels[status] || status;
  };

  const getEducationLevelLabel = (level) => {
    const labels = {
      '01': 'Fundamental Incompleto',
      '02': 'Fundamental Completo',
      '03': 'Médio Incompleto',
      '04': 'Médio Completo',
      '05': 'Superior Incompleto',
      '06': 'Superior Completo',
      '07': 'Pós-graduação'
    };
    return labels[level] || level;
  };

  const getRaceLabel = (race) => {
    const labels = {
      '1': 'Branca',
      '2': 'Preta',
      '3': 'Parda',
      '4': 'Amarela',
      '5': 'Indígena',
      '6': 'Não informado'
    };
    return labels[race] || race;
  };

  const getDocumentTypeLabel = (type) => {
    const labels = {
      '1': 'RG',
      '2': 'CNH',
      '3': 'Passaporte',
      '4': 'Carteira de Trabalho'
    };
    return labels[type] || type;
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error || !worker) {
    return (
      <div className="text-center py-12">
        <p className="text-red-600 mb-4">Erro ao carregar dados do trabalhador</p>
        <button
          onClick={() => navigate('/workers')}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg"
        >
          Voltar para Lista
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <button
              onClick={() => navigate('/workers')}
              className="mr-4 p-2 text-gray-500 hover:text-gray-700"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
            <div className="flex-shrink-0 h-16 w-16 mr-4">
              <div className="h-16 w-16 rounded-full bg-blue-500 flex items-center justify-center">
                <span className="text-white font-bold text-xl">
                  {worker.nome.charAt(0)}
                </span>
              </div>
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                {worker.nome}
              </h1>
              <p className="text-gray-600">
                CPF: {formatCPF(worker.cpf)}
              </p>
            </div>
          </div>
          <Link
            to={`/workers/edit/${worker.id}`}
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium inline-flex items-center"
          >
            <Edit className="w-4 h-4 mr-2" />
            Editar
          </Link>
        </div>
      </div>

      {/* Personal Information */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center mb-4">
          <User className="w-5 h-5 text-blue-600 mr-2" />
          <h2 className="text-xl font-semibold text-gray-900">Dados Pessoais</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-500">Nome Completo</label>
            <p className="mt-1 text-sm text-gray-900">{worker.nome}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">CPF</label>
            <p className="mt-1 text-sm text-gray-900">{formatCPF(worker.cpf)}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">NIS/PIS</label>
            <p className="mt-1 text-sm text-gray-900">{worker.nis || 'Não informado'}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Sexo</label>
            <p className="mt-1 text-sm text-gray-900">Não informado</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Data de Nascimento</label>
            <p className="mt-1 text-sm text-gray-900 flex items-center">
              <Calendar className="w-4 h-4 mr-1" />
              {formatDate(worker.data_nascimento)}
            </p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Estado Civil</label>
            <p className="mt-1 text-sm text-gray-900">Não informado</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Grau de Instrução</label>
            <p className="mt-1 text-sm text-gray-900">Não informado</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Raça/Cor</label>
            <p className="mt-1 text-sm text-gray-900">Não informado</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">UF de Nascimento</label>
            <p className="mt-1 text-sm text-gray-900">{worker.endereco?.uf || 'Não informado'}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Email</label>
            <p className="mt-1 text-sm text-gray-900">{worker.email || 'Não informado'}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Telefone</label>
            <p className="mt-1 text-sm text-gray-900">{worker.telefone || 'Não informado'}</p>
          </div>
        </div>
      </div>

      {/* Address Information */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center mb-4">
          <Home className="w-5 h-5 text-blue-600 mr-2" />
          <h2 className="text-xl font-semibold text-gray-900">Endereço</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-500">Logradouro</label>
            <p className="mt-1 text-sm text-gray-900 flex items-center">
              <MapPin className="w-4 h-4 mr-1" />
              {worker.endereco?.logradouro || 'Não informado'}
            </p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Bairro</label>
            <p className="mt-1 text-sm text-gray-900">{worker.endereco?.bairro || 'Não informado'}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">CEP</label>
            <p className="mt-1 text-sm text-gray-900">{worker.endereco?.cep || 'Não informado'}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Cidade/UF</label>
            <p className="mt-1 text-sm text-gray-900">{worker.endereco?.cidade || 'Não informado'} - {worker.endereco?.uf || 'Não informado'}</p>
          </div>
        </div>
      </div>

      {/* Contact Information */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center mb-4">
          <Phone className="w-5 h-5 text-blue-600 mr-2" />
          <h2 className="text-xl font-semibold text-gray-900">Contato</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-500">Telefone Principal</label>
            <p className="mt-1 text-sm text-gray-900">
              {worker.telefone || 'Não informado'}
            </p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Telefone Alternativo</label>
            <p className="mt-1 text-sm text-gray-900">
              Não informado
            </p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Email Principal</label>
            <p className="mt-1 text-sm text-gray-900">{worker.email || 'Não informado'}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Email Alternativo</label>
            <p className="mt-1 text-sm text-gray-900">Não informado</p>
          </div>
        </div>
      </div>

      {/* Employment Information */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center mb-4">
          <Briefcase className="w-5 h-5 text-blue-600 mr-2" />
          <h2 className="text-xl font-semibold text-gray-900">Dados Trabalhistas</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-500">Código do Cargo</label>
            <p className="mt-1 text-sm text-gray-900">Não informado</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Código da Lotação</label>
            <p className="mt-1 text-sm text-gray-900">Não informado</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Início do Exercício</label>
            <p className="mt-1 text-sm text-gray-900 flex items-center">
              <Calendar className="w-4 h-4 mr-1" />
              Não informado
            </p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">Salário</label>
            <p className="mt-1 text-sm text-gray-900 flex items-center">
              <DollarSign className="w-4 h-4 mr-1" />
              {formatCurrency(worker.labor_lawsuit?.valor_remuneracao || 0)}
            </p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500">NIS/PIS</label>
            <p className="mt-1 text-sm text-gray-900">{worker.nis || 'Não informado'}</p>
          </div>
        </div>
      </div>

      {/* Labor Lawsuit Information */}
      {worker.labor_lawsuit && worker.labor_lawsuit.nr_proc_trab && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <Gavel className="w-5 h-5 text-blue-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">Processo Trabalhista</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-500">Número do Processo</label>
              <p className="mt-1 text-sm text-gray-900 font-mono">{worker.labor_lawsuit.nr_proc_trab}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Data da Sentença</label>
              <p className="mt-1 text-sm text-gray-900 flex items-center">
                <Calendar className="w-4 h-4 mr-1" />
                {formatDate(worker.labor_lawsuit.dt_decisao)}
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Vara Trabalhista</label>
              <p className="mt-1 text-sm text-gray-900">
                Não informado
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Valor Devido</label>
              <p className="mt-1 text-sm text-gray-900">
                {formatCurrency(worker.labor_lawsuit.valor_devido || 0)}</p>
            </div>
          </div>
        </div>
      )}

      {/* Tax Information */}
      {worker.tax_information && worker.tax_information.ano_base && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <Calculator className="w-5 h-5 text-blue-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">Informações Tributárias</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-500">Ano Base</label>
              <p className="mt-1 text-sm text-gray-900">{worker.tax_information.ano_base}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Valor Base Cálculo</label>
              <p className="mt-1 text-sm text-gray-900">
                {worker.tax_information.valor_base_calculo ? 
                  formatCurrency(worker.tax_information.valor_base_calculo) : 'R$ 0,00'}
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Imposto Devido</label>
              <p className="mt-1 text-sm text-gray-900">
                {worker.tax_information.valor_imposto_devido ? 
                  formatCurrency(worker.tax_information.valor_imposto_devido) : 'R$ 0,00'}
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Data Apuração</label>
              <p className="mt-1 text-sm text-gray-900">
                {worker.tax_information.data_apuracao ? 
                  formatDate(worker.tax_information.data_apuracao) : 'Não informado'}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Action Buttons */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex flex-wrap gap-4">
          <Link
            to={`/events?workerId=${worker.id}`}
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg font-medium inline-flex items-center"
          >
            <FileText className="w-4 h-4 mr-2" />
            Gerar Eventos eSocial
          </Link>
          <Link
            to={`/query?cpf=${worker.cpf}`}
            className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg font-medium inline-flex items-center"
          >
            <User className="w-4 h-4 mr-2" />
            Consultar no eSocial
          </Link>
        </div>
      </div>
    </div>
  );
};

export default WorkerView;