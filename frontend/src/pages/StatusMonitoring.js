import React, { useState } from 'react';
import { useQuery } from 'react-query';
import { 
  Activity, 
  CheckCircle, 
  XCircle, 
  Clock, 
  AlertCircle,
  FileText,
  Package,
  Users,
  TrendingUp,
  RefreshCw,
  Eye,
  Calendar
} from 'lucide-react';
import { apiService } from '../utils/api';

const StatusMonitoring = () => {
  const [selectedTab, setSelectedTab] = useState('overview');
  const [refreshing, setRefreshing] = useState(false);

  const { data: healthData, isLoading: healthLoading, refetch: refetchHealth } = useQuery(
    'health',
    () => apiService.health(),
    {
      refetchInterval: 30000 // Refetch every 30 seconds
    }
  );

  const { data: eventsData, isLoading: eventsLoading, refetch: refetchEvents } = useQuery(
    'events',
    () => apiService.getEvents({ limit: 1000 }),
    {
      refetchInterval: 15000 // Refetch every 15 seconds
    }
  );

  const { data: batchesData, isLoading: batchesLoading, refetch: refetchBatches } = useQuery(
    'batches',
    () => apiService.getBatches({ limit: 1000 }),
    {
      refetchInterval: 15000 // Refetch every 15 seconds
    }
  );

  const { data: workersData, isLoading: workersLoading, refetch: refetchWorkers } = useQuery(
    'workers',
    () => apiService.getWorkers({ limit: 1000 }),
    {
      refetchInterval: 60000 // Refetch every minute
    }
  );

  const { data: queriesData, isLoading: queriesLoading, refetch: refetchQueries } = useQuery(
    'queries',
    () => apiService.getQueries({ limit: 1000 }),
    {
      refetchInterval: 30000 // Refetch every 30 seconds
    }
  );

  const events = eventsData?.data || [];
  const batches = batchesData?.data || [];
  const workers = workersData?.data || [];
  const queries = queriesData?.data || [];

  const handleRefreshAll = async () => {
    setRefreshing(true);
    try {
      await Promise.all([
        refetchHealth(),
        refetchEvents(),
        refetchBatches(),
        refetchWorkers(),
        refetchQueries()
      ]);
    } finally {
      setRefreshing(false);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'PENDING':
        return <Clock className="w-4 h-4 text-yellow-500" />;
      case 'SIGNED':
        return <CheckCircle className="w-4 h-4 text-blue-500" />;
      case 'SENT':
        return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'PROCESSED':
        return <CheckCircle className="w-4 h-4 text-green-600" />;
      case 'ERROR':
        return <XCircle className="w-4 h-4 text-red-500" />;
      default:
        return <Clock className="w-4 h-4 text-gray-500" />;
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      'PENDING': 'bg-yellow-100 text-yellow-800',
      'SIGNED': 'bg-blue-100 text-blue-800',
      'SENT': 'bg-green-100 text-green-800',
      'PROCESSED': 'bg-green-100 text-green-800',
      'ERROR': 'bg-red-100 text-red-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getServiceStatusIcon = (status) => {
    switch (status) {
      case 'connected':
      case 'ready':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'error':
        return <XCircle className="w-5 h-5 text-red-500" />;
      default:
        return <AlertCircle className="w-5 h-5 text-yellow-500" />;
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('pt-BR');
  };

  // Calculate statistics
  const eventsByStatus = events.reduce((acc, event) => {
    acc[event.status] = (acc[event.status] || 0) + 1;
    return acc;
  }, {});

  const batchesByStatus = batches.reduce((acc, batch) => {
    acc[batch.status] = (acc[batch.status] || 0) + 1;
    return acc;
  }, {});

  const workersWithLawsuits = workers.filter(w => w.labor_lawsuit?.nr_proc_trab).length;
  const workersWithTaxData = workers.filter(w => w.labor_lawsuit_tax?.per_ref).length;

  const successfulQueries = queries.filter(q => q.status === 'completed').length;
  const recentQueries = queries.filter(q => 
    new Date(q.created_at) > new Date(Date.now() - 24 * 60 * 60 * 1000)
  ).length;

  const tabs = [
    { id: 'overview', name: 'Visão Geral', icon: Activity },
    { id: 'events', name: 'Eventos', icon: FileText },
    { id: 'batches', name: 'Lotes', icon: Package },
    { id: 'workers', name: 'Trabalhadores', icon: Users },
  ];

  const isLoading = healthLoading || eventsLoading || batchesLoading || workersLoading || queriesLoading;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <Activity className="w-8 h-8 text-blue-600 mr-3" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                Monitoramento de Status
              </h1>
              <p className="text-gray-600">
                Acompanhe o status de todos os componentes do sistema
              </p>
            </div>
          </div>
          <button
            onClick={handleRefreshAll}
            disabled={refreshing}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white px-4 py-2 rounded-lg font-medium flex items-center"
          >
            <RefreshCw className={`w-4 h-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
            {refreshing ? 'Atualizando...' : 'Atualizar'}
          </button>
        </div>
      </div>

      {/* System Health */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Status dos Serviços
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {healthData?.data?.services && Object.entries(healthData.data.services).map(([service, status]) => (
            <div key={service} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
              <div className="flex items-center">
                {getServiceStatusIcon(status)}
                <span className="ml-3 text-sm font-medium text-gray-700 capitalize">
                  {service.replace('_', ' ')}
                </span>
              </div>
              <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                status === 'connected' || status === 'ready' 
                  ? 'bg-green-100 text-green-800' 
                  : 'bg-red-100 text-red-800'
              }`}>
                {status}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <Users className="w-8 h-8 text-blue-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Trabalhadores</p>
              <p className="text-2xl font-bold text-gray-900">{workers.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <FileText className="w-8 h-8 text-green-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Eventos</p>
              <p className="text-2xl font-bold text-gray-900">{events.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <Package className="w-8 h-8 text-purple-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Lotes</p>
              <p className="text-2xl font-bold text-gray-900">{batches.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <TrendingUp className="w-8 h-8 text-orange-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Consultas (24h)</p>
              <p className="text-2xl font-bold text-gray-900">{recentQueries}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Detailed Status */}
      <div className="bg-white rounded-lg shadow">
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8 px-6" aria-label="Tabs">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setSelectedTab(tab.id)}
                  className={`${
                    selectedTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm flex items-center`}
                >
                  <Icon className="w-4 h-4 mr-2" />
                  {tab.name}
                </button>
              );
            })}
          </nav>
        </div>

        <div className="p-6">
          {selectedTab === 'overview' && (
            <div className="space-y-6">
              {/* Events by Status */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">
                  Eventos por Status
                </h3>
                <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                  {Object.entries(eventsByStatus).map(([status, count]) => (
                    <div key={status} className="text-center">
                      <div className="flex justify-center mb-2">
                        {getStatusIcon(status)}
                      </div>
                      <div className="text-2xl font-bold text-gray-900">{count}</div>
                      <div className="text-sm text-gray-500">{status}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Additional Stats */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="bg-gray-50 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-2">Trabalhadores</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span>Com Processo Trabalhista:</span>
                      <span className="font-medium">{workersWithLawsuits}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Com Dados Tributários:</span>
                      <span className="font-medium">{workersWithTaxData}</span>
                    </div>
                  </div>
                </div>
                <div className="bg-gray-50 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-2">Consultas</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span>Total:</span>
                      <span className="font-medium">{queries.length}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Bem-sucedidas:</span>
                      <span className="font-medium">{successfulQueries}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {selectedTab === 'events' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-medium text-gray-900">
                  Últimos Eventos
                </h3>
                <span className="text-sm text-gray-500">
                  {events.length} eventos
                </span>
              </div>
              {events.slice(0, 10).map((event) => (
                <div key={event.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                        event.event_type === 'S-2500' ? 'bg-green-100' : 'bg-purple-100'
                      }`}>
                        <FileText className={`w-4 h-4 ${
                          event.event_type === 'S-2500' ? 'text-green-600' : 'text-purple-600'
                        }`} />
                      </div>
                      <div className="ml-4">
                        <div className="text-sm font-medium text-gray-900">
                          {event.event_type}
                        </div>
                        <div className="text-sm text-gray-500">
                          CPF: {event.worker_cpf}
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center space-x-4">
                      <div className="flex items-center">
                        {getStatusIcon(event.status)}
                        <span className={`ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(event.status)}`}>
                          {event.status}
                        </span>
                      </div>
                      <div className="text-sm text-gray-500">
                        {formatDate(event.created_at)}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {selectedTab === 'batches' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-medium text-gray-900">
                  Lotes Enviados
                </h3>
                <span className="text-sm text-gray-500">
                  {batches.length} lotes
                </span>
              </div>
              {batches.map((batch) => (
                <div key={batch.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <Package className="w-5 h-5 text-blue-600 mr-3" />
                      <div>
                        <div className="text-sm font-medium text-gray-900">
                          {batch.batch_id}
                        </div>
                        <div className="text-sm text-gray-500">
                          {batch.event_ids.length} eventos
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center space-x-4">
                      <div className="text-sm text-gray-500 font-mono">
                        {batch.protocol_number}
                      </div>
                      <div className="flex items-center">
                        {getStatusIcon(batch.status)}
                        <span className={`ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(batch.status)}`}>
                          {batch.status}
                        </span>
                      </div>
                      <div className="text-sm text-gray-500">
                        {formatDate(batch.sent_at)}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {selectedTab === 'workers' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-medium text-gray-900">
                  Estatísticas de Trabalhadores
                </h3>
                <span className="text-sm text-gray-500">
                  {workers.length} trabalhadores
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <div className="bg-gray-50 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-2">Por Status</h4>
                  <div className="space-y-1 text-sm">
                    <div className="flex justify-between">
                      <span>Ativos:</span>
                      <span className="font-medium">
                        {workers.length}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span>Com Processo:</span>
                      <span className="font-medium">
                        {workers.filter(w => w.labor_lawsuit && w.labor_lawsuit.nr_proc_trab).length}
                      </span>
                    </div>
                  </div>
                </div>
                <div className="bg-gray-50 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-2">Processos</h4>
                  <div className="space-y-1 text-sm">
                    <div className="flex justify-between">
                      <span>Com Processo:</span>
                      <span className="font-medium">{workersWithLawsuits}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Sem Processo:</span>
                      <span className="font-medium">{workers.length - workersWithLawsuits}</span>
                    </div>
                  </div>
                </div>
                <div className="bg-gray-50 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 mb-2">Tributário</h4>
                  <div className="space-y-1 text-sm">
                    <div className="flex justify-between">
                      <span>Com Dados:</span>
                      <span className="font-medium">{workersWithTaxData}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Sem Dados:</span>
                      <span className="font-medium">{workers.length - workersWithTaxData}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Last Updated */}
      <div className="bg-gray-50 rounded-lg p-4">
        <div className="flex items-center text-sm text-gray-600">
          <Calendar className="w-4 h-4 mr-2" />
          <span>Última atualização: {new Date().toLocaleString('pt-BR')}</span>
          <span className="ml-4">
            Atualização automática a cada {selectedTab === 'overview' ? '30' : '15'} segundos
          </span>
        </div>
      </div>
    </div>
  );
};

export default StatusMonitoring;