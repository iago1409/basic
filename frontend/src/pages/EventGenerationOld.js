import React, { useState } from 'react';
import { useQuery } from 'react-query';
import { useSearchParams } from 'react-router-dom';
import { 
  FileText, 
  Users, 
  Play, 
  Eye, 
  PenTool,
  CheckCircle,
  XCircle,
  Clock,
  Package
} from 'lucide-react';
import { apiService } from '../utils/api';
import toast from 'react-hot-toast';

const EventGeneration = () => {
  const [searchParams] = useSearchParams();
  const preselectedWorkerId = searchParams.get('workerId');
  const [selectedWorker, setSelectedWorker] = useState(preselectedWorkerId || '');
  const [generatingEvent, setGeneratingEvent] = useState(null);
  const [signingEvent, setSigningEvent] = useState(null);
  const [xmlPreview, setXmlPreview] = useState(null);

  const { data: workersData, isLoading: loadingWorkers } = useQuery(
    'workers',
    () => apiService.getWorkers({ limit: 1000 })
  );

  const { data: eventsData, isLoading: loadingEvents, refetch: refetchEvents } = useQuery(
    'events',
    () => apiService.getEvents({ limit: 1000 }),
    {
      refetchInterval: 5000 // Refetch every 5 seconds
    }
  );

  const workers = workersData?.data || [];
  const events = eventsData?.data || [];

  const filteredWorkers = workers.filter(worker => 
    worker.labor_lawsuit && worker.labor_lawsuit.nr_proc_trab
  );

  const generateEvent = async (eventType, workerId) => {
    if (!workerId) {
      toast.error('Selecione um trabalhador');
      return;
    }

    setGeneratingEvent(eventType);
    try {
      let response;
      if (eventType === 'S-2500') {
        response = await apiService.generateS2500Event(workerId);
      } else if (eventType === 'S-2501') {
        response = await apiService.generateS2501Event(workerId);
      }
      
      toast.success(`Evento ${eventType} gerado com sucesso`);
      setXmlPreview(response.data.xml_content);
      refetchEvents();
    } catch (error) {
      toast.error(`Erro ao gerar evento ${eventType}`);
      console.error('Error generating event:', error);
    } finally {
      setGeneratingEvent(null);
    }
  };

  const signEvent = async (eventId) => {
    setSigningEvent(eventId);
    try {
      await apiService.signEvent(eventId);
      toast.success('Evento assinado com sucesso');
      refetchEvents();
    } catch (error) {
      toast.error('Erro ao assinar evento');
      console.error('Error signing event:', error);
    } finally {
      setSigningEvent(null);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'PENDING':
        return <Clock className="w-4 h-4 text-yellow-500" />;
      case 'SIGNED':
        return <PenTool className="w-4 h-4 text-blue-500" />;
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

  const getStatusLabel = (status) => {
    const labels = {
      'PENDING': 'Pendente',
      'SIGNED': 'Assinado',
      'SENT': 'Enviado',
      'PROCESSED': 'Processado',
      'ERROR': 'Erro'
    };
    return labels[status] || status;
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

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('pt-BR');
  };

  const selectedWorkerData = workers.find(w => w.id === selectedWorker);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center">
          <FileText className="w-8 h-8 text-blue-600 mr-3" />
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Geração de Eventos eSocial
            </h1>
            <p className="text-gray-600">
              Gere eventos S-2500 e S-2501 para trabalhadores
            </p>
          </div>
        </div>
      </div>

      {/* Worker Selection */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Selecionar Trabalhador
        </h2>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Trabalhador com Processo Trabalhista
            </label>
            <select
              value={selectedWorker}
              onChange={(e) => setSelectedWorker(e.target.value)}
              className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            >
              <option value="">Selecione um trabalhador...</option>
              {filteredWorkers.map((worker) => (
                <option key={worker.id} value={worker.id}>
                  {worker.nome} - CPF: {worker.cpf}
                </option>
              ))}
            </select>
          </div>

          {selectedWorkerData && (
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <h3 className="font-medium text-gray-900 mb-2">Dados do Trabalhador Selecionado</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="font-medium text-gray-700">Nome:</span>
                  <span className="ml-2">{selectedWorkerData.nome}</span>
                </div>
                <div>
                  <span className="font-medium text-gray-700">CPF:</span>
                  <span className="ml-2">{selectedWorkerData.cpf}</span>
                </div>
                <div>
                  <span className="font-medium text-gray-700">Processo:</span>
                  <span className="ml-2">{selectedWorkerData.labor_lawsuit?.nr_proc_trab}</span>
                </div>
                <div>
                  <span className="font-medium text-gray-700">Salário:</span>
                  <span className="ml-2">
                    R$ {selectedWorkerData.labor_lawsuit?.valor_remuneracao?.toLocaleString('pt-BR', { minimumFractionDigits: 2 }) || '0,00'}
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Event Generation */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Gerar Eventos
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* S-2500 Event */}
          <div className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-center mb-3">
              <FileText className="w-6 h-6 text-green-600 mr-2" />
              <h3 className="text-lg font-medium text-gray-900">S-2500</h3>
            </div>
            <p className="text-sm text-gray-600 mb-4">
              Processo Trabalhista - Gera evento para registro de processo trabalhista
            </p>
            <div className="space-y-2">
              <div className="text-sm text-gray-600">
                <strong>Requisitos:</strong>
                <ul className="mt-1 ml-4 list-disc">
                  <li>Dados do processo trabalhista</li>
                  <li>Informações da vara</li>
                  <li>Data da sentença</li>
                </ul>
              </div>
              <button
                onClick={() => generateEvent('S-2500', selectedWorker)}
                disabled={!selectedWorker || generatingEvent === 'S-2500'}
                className="w-full bg-green-600 hover:bg-green-700 disabled:bg-gray-300 text-white px-4 py-2 rounded-lg font-medium flex items-center justify-center"
              >
                {generatingEvent === 'S-2500' ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Gerando...
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4 mr-2" />
                    Gerar S-2500
                  </>
                )}
              </button>
            </div>
          </div>

          {/* S-2501 Event */}
          <div className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-center mb-3">
              <FileText className="w-6 h-6 text-purple-600 mr-2" />
              <h3 className="text-lg font-medium text-gray-900">S-2501</h3>
            </div>
            <p className="text-sm text-gray-600 mb-4">
              Tributos de Processo Trabalhista - Gera evento para informações tributárias
            </p>
            <div className="space-y-2">
              <div className="text-sm text-gray-600">
                <strong>Requisitos:</strong>
                <ul className="mt-1 ml-4 list-disc">
                  <li>Dados tributários</li>
                  <li>Valores de contribuição</li>
                  <li>Informações de IRRF e FGTS</li>
                </ul>
              </div>
              <button
                onClick={() => generateEvent('S-2501', selectedWorker)}
                disabled={!selectedWorker || generatingEvent === 'S-2501'}
                className="w-full bg-purple-600 hover:bg-purple-700 disabled:bg-gray-300 text-white px-4 py-2 rounded-lg font-medium flex items-center justify-center"
              >
                {generatingEvent === 'S-2501' ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Gerando...
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4 mr-2" />
                    Gerar S-2501
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* XML Preview */}
      {xmlPreview && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">
              Preview do XML Gerado
            </h2>
            <button
              onClick={() => setXmlPreview(null)}
              className="text-gray-500 hover:text-gray-700"
            >
              <XCircle className="w-5 h-5" />
            </button>
          </div>
          <div className="bg-gray-50 rounded-lg p-4 overflow-x-auto">
            <pre className="text-sm text-gray-800 whitespace-pre-wrap">
              {xmlPreview}
            </pre>
          </div>
        </div>
      )}

      {/* Events List */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">
            Eventos Gerados
          </h2>
          <div className="flex items-center space-x-2">
            <div className="text-sm text-gray-600">
              {events.length} eventos
            </div>
          </div>
        </div>

        {loadingEvents ? (
          <div className="flex items-center justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          </div>
        ) : events.length === 0 ? (
          <div className="text-center py-8">
            <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">Nenhum evento gerado ainda</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Evento
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Trabalhador
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Data de Criação
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Ações
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {events.map((event) => (
                  <tr key={event.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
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
                            ID: {event.event_id}
                          </div>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-gray-900">
                        CPF: {event.worker_cpf}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        {getStatusIcon(event.status)}
                        <span className={`ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(event.status)}`}>
                          {getStatusLabel(event.status)}
                        </span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatDate(event.created_at)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <div className="flex space-x-2">
                        <button
                          onClick={() => setXmlPreview(event.raw_xml)}
                          className="text-blue-600 hover:text-blue-900"
                          title="Visualizar XML"
                        >
                          <Eye className="w-4 h-4" />
                        </button>
                        {event.status === 'PENDING' && (
                          <button
                            onClick={() => signEvent(event.event_id)}
                            disabled={signingEvent === event.event_id}
                            className="text-green-600 hover:text-green-900 disabled:opacity-50"
                            title="Assinar Evento"
                          >
                            {signingEvent === event.event_id ? (
                              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-green-600"></div>
                            ) : (
                              <PenTool className="w-4 h-4" />
                            )}
                          </button>
                        )}
                      </div>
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
          Instruções para Geração de Eventos
        </h3>
        <div className="text-sm text-blue-800 space-y-2">
          <p>
            <strong>1.</strong> Selecione um trabalhador que possua dados de processo trabalhista
          </p>
          <p>
            <strong>2.</strong> Gere o evento S-2500 para registrar o processo trabalhista
          </p>
          <p>
            <strong>3.</strong> Gere o evento S-2501 para informações tributárias (se necessário)
          </p>
          <p>
            <strong>4.</strong> Assine digitalmente os eventos gerados
          </p>
          <p>
            <strong>5.</strong> Agrupe os eventos em lotes para envio ao eSocial
          </p>
        </div>
      </div>
    </div>
  );
};

export default EventGeneration;