import React from 'react';
import { useQuery } from 'react-query';
import { Link } from 'react-router-dom';
import { 
  Users, 
  FileText, 
  Package, 
  Search, 
  Activity,
  CheckCircle,
  XCircle,
  Clock,
  AlertCircle
} from 'lucide-react';
import { apiService } from '../utils/api';

const Dashboard = () => {
  const { data: healthData, isLoading: healthLoading } = useQuery(
    'health',
    () => apiService.health()
  );

  const { data: workersData } = useQuery(
    'workers-count',
    () => apiService.getWorkers({ limit: 1000 })
  );

  const { data: eventsData } = useQuery(
    'events-count',
    () => apiService.getEvents({ limit: 1000 })
  );

  const { data: batchesData } = useQuery(
    'batches-count',
    () => apiService.getBatches({ limit: 1000 })
  );

  const stats = [
    {
      name: 'Trabalhadores',
      value: workersData?.data?.length || 0,
      icon: Users,
      color: 'bg-blue-500',
      href: '/workers'
    },
    {
      name: 'Eventos',
      value: eventsData?.data?.length || 0,
      icon: FileText,
      color: 'bg-green-500',
      href: '/events'
    },
    {
      name: 'Lotes',
      value: batchesData?.data?.length || 0,
      icon: Package,
      color: 'bg-purple-500',
      href: '/batches'
    },
    {
      name: 'Status do Sistema',
      value: healthLoading ? 'Carregando...' : 'Operacional',
      icon: Activity,
      color: 'bg-orange-500',
      href: '/status'
    }
  ];

  const quickActions = [
    {
      name: 'Novo Trabalhador',
      description: 'Cadastrar novo trabalhador',
      href: '/workers/new',
      icon: Users,
      color: 'bg-blue-500'
    },
    {
      name: 'Gerar Evento',
      description: 'Gerar evento S-2500 ou S-2501',
      href: '/events',
      icon: FileText,
      color: 'bg-green-500'
    },
    {
      name: 'Consultar CPF',
      description: 'Consultar dados no eSocial',
      href: '/query',
      icon: Search,
      color: 'bg-purple-500'
    },
    {
      name: 'Monitorar Status',
      description: 'Acompanhar processamento',
      href: '/status',
      icon: Activity,
      color: 'bg-orange-500'
    }
  ];

  const getStatusIcon = (status) => {
    switch (status) {
      case 'healthy':
      case 'connected':
      case 'ready':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'error':
        return <XCircle className="w-5 h-5 text-red-500" />;
      case 'loading':
        return <Clock className="w-5 h-5 text-yellow-500" />;
      default:
        return <AlertCircle className="w-5 h-5 text-gray-500" />;
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              Sistema eSocial
            </h1>
            <p className="mt-2 text-gray-600">
              Gestão de trabalhadores e integração com o eSocial
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-500">
              {new Date().toLocaleDateString('pt-BR')}
            </p>
            <p className="text-lg font-semibold text-blue-600">
              {healthLoading ? 'Carregando...' : 'Sistema Operacional'}
            </p>
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <Link
              key={stat.name}
              to={stat.href}
              className="bg-white rounded-lg shadow p-6 hover:shadow-md transition-shadow"
            >
              <div className="flex items-center">
                <div className={`${stat.color} rounded-md p-3`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-500">
                    {stat.name}
                  </p>
                  <p className="text-2xl font-semibold text-gray-900">
                    {stat.value}
                  </p>
                </div>
              </div>
            </Link>
          );
        })}
      </div>

      {/* System Status */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Status dos Serviços
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {healthData?.data?.services && Object.entries(healthData.data.services).map(([service, status]) => (
            <div key={service} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center">
                {getStatusIcon(status)}
                <span className="ml-2 text-sm font-medium text-gray-700 capitalize">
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

      {/* Quick Actions */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Ações Rápidas
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {quickActions.map((action) => {
            const Icon = action.icon;
            return (
              <Link
                key={action.name}
                to={action.href}
                className="group relative rounded-lg p-6 bg-gray-50 hover:bg-gray-100 transition-colors"
              >
                <div>
                  <span className={`${action.color} rounded-lg inline-flex p-3 ring-4 ring-white`}>
                    <Icon className="w-6 h-6 text-white" />
                  </span>
                </div>
                <div className="mt-8">
                  <h3 className="text-lg font-medium text-gray-900 group-hover:text-blue-600">
                    {action.name}
                  </h3>
                  <p className="mt-2 text-sm text-gray-500">
                    {action.description}
                  </p>
                </div>
              </Link>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;