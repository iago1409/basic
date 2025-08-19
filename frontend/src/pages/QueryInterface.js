import React, { useState } from 'react';
import { useQuery } from 'react-query';
import { useSearchParams } from 'react-router-dom';
import { 
  Search, 
  User, 
  FileText, 
  Calendar, 
  MapPin,
  Phone,
  Mail,
  AlertCircle,
  CheckCircle,
  ExternalLink
} from 'lucide-react';
import { apiService } from '../utils/api';
import toast from 'react-hot-toast';

const QueryInterface = () => {
  const [searchParams] = useSearchParams();
  const prefilledCpf = searchParams.get('cpf');
  const [cpf, setCpf] = useState(prefilledCpf || '');
  const [querying, setQuerying] = useState(false);
  const [queryResult, setQueryResult] = useState(null);
  const [localWorkerData, setLocalWorkerData] = useState(null);

  const { data: queriesData, refetch: refetchQueries } = useQuery(
    'queries',
    () => apiService.getQueries({ limit: 1000 }),
    {
      refetchInterval: 10000
    }
  );

  const queries = queriesData?.data || [];

  const formatCPF = (cpf) => {
    const cleaned = cpf.replace(/\D/g, '');
    return cleaned.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
  };

  const handleCpfChange = (e) => {
    const value = e.target.value.replace(/\D/g, '');
    if (value.length <= 11) {
      setCpf(value);
    }
  };

  const searchLocalWorker = async (cpfNumber) => {
    try {
      const response = await apiService.getWorkerByCpf(cpfNumber);
      setLocalWorkerData(response.data);
      return response.data;
    } catch (error) {
      setLocalWorkerData(null);
      return null;
    }
  };

  const queryESocial = async () => {
    if (!cpf || cpf.length !== 11) {
      toast.error('Digite um CPF válido');
      return;
    }

    setQuerying(true);
    setQueryResult(null);

    try {
      // First, search for local worker data
      const localWorker = await searchLocalWorker(cpf);
      
      // Then query eSocial
      const response = await apiService.queryWorkerEsocial(cpf);
      setQueryResult(response.data);
      
      toast.success('Consulta realizada com sucesso');
      refetchQueries();
    } catch (error) {
      toast.error('Erro ao consultar CPF no eSocial');
      console.error('Error querying eSocial:', error);
    } finally {
      setQuerying(false);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('pt-BR');
  };

  const getEventStatusColor = (status) => {
    const colors = {
      'processed': 'bg-green-100 text-green-800',
      'sent': 'bg-blue-100 text-blue-800',
      'error': 'bg-red-100 text-red-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center">
          <Search className="w-8 h-8 text-blue-600 mr-3" />
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Consulta por CPF
            </h1>
            <p className="text-gray-600">
              Consulte dados de trabalhadores no eSocial
            </p>
          </div>
        </div>
      </div>

      {/* Search Form */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Buscar Trabalhador
        </h2>
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              CPF do Trabalhador
            </label>
            <input
              type="text"
              value={formatCPF(cpf)}
              onChange={handleCpfChange}
              placeholder="123.456.789-01"
              className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            />
          </div>
          <div className="flex items-end">
            <button
              onClick={queryESocial}
              disabled={querying || !cpf}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white px-6 py-2 rounded-lg font-medium flex items-center"
            >
              {querying ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Consultando...
                </>
              ) : (
                <>
                  <Search className="w-4 h-4 mr-2" />
                  Consultar
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Local Worker Data */}
      {localWorkerData && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <User className="w-5 h-5 text-green-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">
              Dados Locais do Trabalhador
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-500">Nome</label>
              <p className="mt-1 text-sm text-gray-900">{localWorkerData.nome}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">CPF</label>
              <p className="mt-1 text-sm text-gray-900">{formatCPF(localWorkerData.cpf)}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Data de Nascimento</label>
              <p className="mt-1 text-sm text-gray-900 flex items-center">
                <Calendar className="w-4 h-4 mr-1" />
                {new Date(localWorkerData.data_nascimento).toLocaleDateString('pt-BR')}
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Sexo</label>
              <p className="mt-1 text-sm text-gray-900">
                Não informado
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Salário</label>
              <p className="mt-1 text-sm text-gray-900">
                R$ {localWorkerData.labor_lawsuit?.valor_remuneracao?.toLocaleString('pt-BR', { minimumFractionDigits: 2 }) || '0,00'}
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-500">Processo Trabalhista</label>
              <p className="mt-1 text-sm text-gray-900">
                {localWorkerData.labor_lawsuit?.nr_proc_trab || 'Não possui'}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* eSocial Query Result */}
      {queryResult && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <ExternalLink className="w-5 h-5 text-blue-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">
              Resultado da Consulta eSocial
            </h2>
          </div>
          
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-500">Status da Consulta</label>
                <p className="mt-1 text-sm text-gray-900 flex items-center">
                  {queryResult.query_status === 'completed' ? (
                    <CheckCircle className="w-4 h-4 text-green-500 mr-1" />
                  ) : (
                    <AlertCircle className="w-4 h-4 text-yellow-500 mr-1" />
                  )}
                  {queryResult.query_status}
                </p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-500">CPF Consultado</label>
                <p className="mt-1 text-sm text-gray-900">{formatCPF(queryResult.cpf)}</p>
              </div>
            </div>

            {queryResult.esocial_data && (
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-3">
                  Dados do eSocial
                </h3>
                
                {queryResult.esocial_data.status === 'found' ? (
                  <div className="space-y-4">
                    <div className="bg-green-50 rounded-lg p-4">
                      <div className="flex items-center">
                        <CheckCircle className="w-5 h-5 text-green-600 mr-2" />
                        <span className="text-green-800 font-medium">
                          Trabalhador encontrado no eSocial
                        </span>
                      </div>
                    </div>

                    {queryResult.esocial_data.events && queryResult.esocial_data.events.length > 0 && (
                      <div>
                        <h4 className="font-medium text-gray-900 mb-2">Eventos Encontrados</h4>
                        <div className="space-y-2">
                          {queryResult.esocial_data.events.map((event, index) => (
                            <div key={index} className="border border-gray-200 rounded-lg p-3">
                              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-2">
                                <div>
                                  <label className="block text-xs font-medium text-gray-500">Tipo</label>
                                  <p className="text-sm text-gray-900">{event.event_type}</p>
                                </div>
                                <div>
                                  <label className="block text-xs font-medium text-gray-500">ID do Evento</label>
                                  <p className="text-sm text-gray-900 font-mono">{event.event_id}</p>
                                </div>
                                <div>
                                  <label className="block text-xs font-medium text-gray-500">Status</label>
                                  <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getEventStatusColor(event.status)}`}>
                                    {event.status}
                                  </span>
                                </div>
                                <div>
                                  <label className="block text-xs font-medium text-gray-500">Data</label>
                                  <p className="text-sm text-gray-900">
                                    {new Date(event.timestamp).toLocaleDateString('pt-BR')}
                                  </p>
                                </div>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="bg-yellow-50 rounded-lg p-4">
                    <div className="flex items-center">
                      <AlertCircle className="w-5 h-5 text-yellow-600 mr-2" />
                      <span className="text-yellow-800 font-medium">
                        Trabalhador não encontrado no eSocial
                      </span>
                    </div>
                  </div>
                )}

                {queryResult.esocial_data.mock && (
                  <div className="bg-blue-50 rounded-lg p-4">
                    <div className="flex items-center">
                      <AlertCircle className="w-5 h-5 text-blue-600 mr-2" />
                      <span className="text-blue-800 font-medium">
                        Dados simulados - Ambiente de teste
                      </span>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Query History */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Histórico de Consultas
        </h2>

        {queries.length === 0 ? (
          <div className="text-center py-8">
            <Search className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">Nenhuma consulta realizada ainda</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    CPF
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Tipo
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Data
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Resultado
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {queries.map((query) => (
                  <tr key={query.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-gray-900">
                        {formatCPF(query.cpf)}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-gray-900">
                        {query.query_type}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        query.status === 'completed' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {query.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatDate(query.created_at)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {query.response_data?.status === 'found' ? (
                        <span className="text-green-600">Encontrado</span>
                      ) : (
                        <span className="text-yellow-600">Não encontrado</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Instructions */}
      <div className="bg-blue-50 rounded-lg p-6">
        <h3 className="text-lg font-medium text-blue-900 mb-2">
          Instruções para Consulta
        </h3>
        <div className="text-sm text-blue-800 space-y-2">
          <p>
            <strong>1.</strong> Digite o CPF do trabalhador que deseja consultar
          </p>
          <p>
            <strong>2.</strong> O sistema primeiro busca dados locais do trabalhador
          </p>
          <p>
            <strong>3.</strong> Em seguida, consulta os dados no eSocial
          </p>
          <p>
            <strong>4.</strong> Os resultados mostram eventos e status no eSocial
          </p>
          <p>
            <strong>5.</strong> Todas as consultas são registradas no histórico
          </p>
        </div>
      </div>
    </div>
  );
};

export default QueryInterface;