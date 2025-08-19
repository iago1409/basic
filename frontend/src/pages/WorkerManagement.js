import React, { useState } from 'react';
import { useQuery } from 'react-query';
import { Link } from 'react-router-dom';
import { 
  Plus, 
  Edit, 
  Eye, 
  Trash2, 
  Search,
  Users,
  FileText,
  Package
} from 'lucide-react';
import { apiService } from '../utils/api';
import toast from 'react-hot-toast';

const WorkerManagement = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 10;

  // CPF formatting utilities
  const formatCPF = (cpf) => {
    if (!cpf) return '';
    const cleaned = cpf.replace(/\D/g, '');
    if (cleaned.length <= 11) {
      return cleaned.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
    }
    return cpf;
  };

  const cleanCPF = (cpf) => {
    return cpf.replace(/\D/g, '');
  };

  const handleSearchChange = (e) => {
    const value = e.target.value;
    
    // If the input contains only numbers, apply CPF formatting
    if (/^\d+$/.test(value) && value.length <= 11) {
      const formatted = formatCPF(value);
      setSearchTerm(formatted);
    } else {
      setSearchTerm(value);
    }
  };

  const { data: workersData, isLoading, error, refetch } = useQuery(
    'workers',
    async () => {
      try {
        console.log('Fetching workers...');
        const response = await apiService.getWorkers({ limit: 1000 });
        console.log('Workers response:', response);
        
        if (response && response.data && Array.isArray(response.data)) {
          console.log(`Successfully loaded ${response.data.length} workers`);
          return response.data;
        } else {
          console.error('Invalid response structure:', response);
          throw new Error('Invalid response structure');
        }
      } catch (err) {
        console.error('Error in workers query:', err);
        throw err;
      }
    },
    {
      retry: 3,
      retryDelay: 1000,
      staleTime: 0, // Always fetch fresh data
      cacheTime: 0, // Don't cache
      onError: (error) => {
        console.error('Query error:', error);
        toast.error(`Erro ao carregar trabalhadores: ${error.message}`);
      },
      onSuccess: (data) => {
        console.log('Workers loaded successfully:', data?.length || 0);
      }
    }
  );

  const workers = Array.isArray(workersData) ? workersData : [];

  // Enhanced filter function that handles both formatted and unformatted CPF
  const filteredWorkers = workers.filter(worker => {
    const searchLower = searchTerm.toLowerCase();
    const searchCleaned = cleanCPF(searchTerm);
    const workerCPFCleaned = cleanCPF(worker.cpf);
    const workerCPFFormatted = formatCPF(worker.cpf);
    
    return (
      worker.nome.toLowerCase().includes(searchLower) ||
      worker.cpf.includes(searchTerm) ||
      workerCPFCleaned.includes(searchCleaned) ||
      workerCPFFormatted.includes(searchTerm)
    );
  });

  // Pagination
  const totalPages = Math.ceil(filteredWorkers.length / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const paginatedWorkers = filteredWorkers.slice(startIndex, startIndex + itemsPerPage);

  const handleDelete = async (workerId, workerName) => {
    if (window.confirm(`Tem certeza que deseja excluir o trabalhador ${workerName}?`)) {
      try {
        await apiService.deleteWorker(workerId);
        toast.success('Trabalhador excluído com sucesso');
        refetch();
      } catch (error) {
        toast.error('Erro ao excluir trabalhador');
        console.error('Error deleting worker:', error);
      }
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('pt-BR');
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <Users className="w-8 h-8 text-blue-600 mr-3" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                Gestão de Trabalhadores
              </h1>
              <p className="text-gray-600">
                Gerencie informações dos trabalhadores
              </p>
            </div>
          </div>
          <Link
            to="/workers/new"
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium inline-flex items-center mr-2"
          >
            <Plus className="w-4 h-4 mr-2" />
            Novo Trabalhador
          </Link>
          <button
            onClick={() => {
              console.log('Manual refresh clicked');
              refetch();
            }}
            className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-lg font-medium inline-flex items-center"
          >
            🔄 Atualizar
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center">
            <div className="text-red-600 mr-3">⚠️</div>
            <div>
              <h3 className="text-red-800 font-medium">Erro ao carregar trabalhadores</h3>
              <p className="text-red-600 text-sm mt-1">{error.message}</p>
              <button
                onClick={() => refetch()}
                className="mt-2 text-red-700 underline text-sm hover:text-red-900"
              >
                Tentar novamente
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Debug Info */}
      {process.env.NODE_ENV === 'development' && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 text-xs">
          <strong>Debug:</strong> Workers loaded: {workers.length} | 
          Loading: {isLoading ? 'Yes' : 'No'} | 
          Error: {error ? 'Yes' : 'No'} |
          Data type: {typeof workersData}
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <Users className="w-8 h-8 text-blue-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Total de Trabalhadores</p>
              <p className="text-2xl font-bold text-gray-900">{workers.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <FileText className="w-8 h-8 text-green-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Com Processo Trabalhista</p>
              <p className="text-2xl font-bold text-gray-900">
                {workers.filter(w => w.labor_lawsuit).length}
              </p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <Package className="w-8 h-8 text-purple-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Com Dados Tributários</p>
              <p className="text-2xl font-bold text-gray-900">
                {workers.filter(w => w.labor_lawsuit_tax).length}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Search and Filters */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex flex-col md:flex-row gap-4">
          <div className="flex-1">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Buscar por nome ou CPF (ex: 123.456.789-01)..."
                value={searchTerm}
                onChange={handleSearchChange}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
          </div>
          <div className="flex items-center text-sm text-gray-600">
            Mostrando {paginatedWorkers.length} de {filteredWorkers.length} trabalhadores
          </div>
        </div>
      </div>

      {/* Workers Table */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Trabalhador
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  CPF
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Data de Nascimento
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Remuneração
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {paginatedWorkers.map((worker) => (
                <tr key={worker.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className="flex-shrink-0 h-10 w-10">
                        <div className="h-10 w-10 rounded-full bg-blue-500 flex items-center justify-center">
                          <span className="text-white font-medium">
                            {worker.nome.charAt(0)}
                          </span>
                        </div>
                      </div>
                      <div className="ml-4">
                        <div className="text-sm font-medium text-gray-900">
                          {worker.nome}
                        </div>
                        <div className="text-sm text-gray-500">
                          {worker.telefone || 'Não informado'}
                        </div>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {formatCPF(worker.cpf)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {formatDate(worker.data_nascimento)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    R$ {worker.labor_lawsuit?.valor_remuneracao?.toLocaleString('pt-BR', { minimumFractionDigits: 2 }) || '0,00'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex space-x-2">
                      {worker.labor_lawsuit && (
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                          Processo
                        </span>
                      )}
                      {worker.labor_lawsuit_tax && (
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                          Tributário
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex space-x-2">
                      <Link
                        to={`/workers/view/${worker.id}`}
                        className="text-blue-600 hover:text-blue-900"
                        title="Visualizar"
                      >
                        <Eye className="w-4 h-4" />
                      </Link>
                      <Link
                        to={`/workers/edit/${worker.id}`}
                        className="text-green-600 hover:text-green-900"
                        title="Editar"
                      >
                        <Edit className="w-4 h-4" />
                      </Link>
                      <button
                        onClick={() => handleDelete(worker.id, worker.nome)}
                        className="text-red-600 hover:text-red-900"
                        title="Excluir"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="bg-white px-4 py-3 flex items-center justify-between border-t border-gray-200">
            <div className="flex-1 flex justify-between sm:hidden">
              <button
                onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                disabled={currentPage === 1}
                className="relative inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50"
              >
                Anterior
              </button>
              <button
                onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                disabled={currentPage === totalPages}
                className="ml-3 relative inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50"
              >
                Próxima
              </button>
            </div>
            <div className="hidden sm:flex-1 sm:flex sm:items-center sm:justify-between">
              <div>
                <p className="text-sm text-gray-700">
                  Mostrando{' '}
                  <span className="font-medium">{startIndex + 1}</span>
                  {' '}até{' '}
                  <span className="font-medium">
                    {Math.min(startIndex + itemsPerPage, filteredWorkers.length)}
                  </span>
                  {' '}de{' '}
                  <span className="font-medium">{filteredWorkers.length}</span>
                  {' '}resultados
                </p>
              </div>
              <div>
                <nav className="relative z-0 inline-flex rounded-md shadow-sm -space-x-px">
                  <button
                    onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                    disabled={currentPage === 1}
                    className="relative inline-flex items-center px-2 py-2 rounded-l-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50 disabled:opacity-50"
                  >
                    Anterior
                  </button>
                  {[...Array(totalPages)].map((_, i) => (
                    <button
                      key={i + 1}
                      onClick={() => setCurrentPage(i + 1)}
                      className={`relative inline-flex items-center px-4 py-2 border text-sm font-medium ${
                        currentPage === i + 1
                          ? 'z-10 bg-blue-50 border-blue-500 text-blue-600'
                          : 'bg-white border-gray-300 text-gray-500 hover:bg-gray-50'
                      }`}
                    >
                      {i + 1}
                    </button>
                  ))}
                  <button
                    onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                    disabled={currentPage === totalPages}
                    className="relative inline-flex items-center px-2 py-2 rounded-r-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50 disabled:opacity-50"
                  >
                    Próxima
                  </button>
                </nav>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Empty State */}
      {filteredWorkers.length === 0 && (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <Users className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            {searchTerm ? 'Nenhum trabalhador encontrado' : 'Nenhum trabalhador cadastrado'}
          </h3>
          <p className="text-gray-500 mb-6">
            {searchTerm 
              ? 'Tente alterar os termos de busca'
              : 'Comece cadastrando seu primeiro trabalhador'
            }
          </p>
          {!searchTerm && (
            <Link
              to="/workers/new"
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium inline-flex items-center"
            >
              <Plus className="w-4 h-4 mr-2" />
              Cadastrar Trabalhador
            </Link>
          )}
        </div>
      )}
    </div>
  );
};

export default WorkerManagement;