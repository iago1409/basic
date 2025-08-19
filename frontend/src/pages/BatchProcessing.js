import React, { useState } from 'react';
import { useQuery } from 'react-query';
import { 
  Package, 
  Send, 
  CheckCircle, 
  XCircle, 
  Clock, 
  FileText,
  Eye,
  Plus,
  Search
} from 'lucide-react';
import { apiService } from '../utils/api';
import toast from 'react-hot-toast';

const BatchProcessing = () => {
  const [selectedEvents, setSelectedEvents] = useState([]);
  const [sendingBatch, setSendingBatch] = useState(false);
  const [queryingStatus, setQueryingStatus] = useState(null);

  // CPF formatting function
  const formatCPF = (cpf) => {
    if (!cpf) return 'N/A';
    const cleanCPF = cpf.replace(/\D/g, '');
    if (cleanCPF.length !== 11) return cpf;
    return cleanCPF.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
  };

  const { data: eventsData, isLoading: loadingEvents, refetch: refetchEvents } = useQuery(
    'events',
    () => apiService.getEvents({ limit: 1000 }),
    {
      refetchInterval: 10000 // Refetch every 10 seconds
    }
  );

  const { data: batchesData, isLoading: loadingBatches, refetch: refetchBatches } = useQuery(
    'batches',
    () => apiService.getBatches({ limit: 1000 }),
    {
      refetchInterval: 10000 // Refetch every 10 seconds
    }
  );

  const events = eventsData?.data || [];
  const batches = batchesData?.data || [];

  // Filter events that are signed and ready to be sent
  const readyEvents = events.filter(event => event.status === 'SIGNED');
  const sentEvents = events.filter(event => ['SENT', 'PROCESSED'].includes(event.status));

  const handleSelectEvent = (eventId) => {
    setSelectedEvents(prev => 
      prev.includes(eventId) 
        ? prev.filter(id => id !== eventId)
        : [...prev, eventId]
    );
  };

  const handleSelectAll = () => {
    if (selectedEvents.length === readyEvents.length) {
      setSelectedEvents([]);
    } else {
      setSelectedEvents(readyEvents.map(event => event.event_id));
    }
  };

  const sendBatch = async () => {
    if (selectedEvents.length === 0) {
      toast.error('Selecione pelo menos um evento');
      return;
    }

    setSendingBatch(true);
    try {
      const response = await apiService.sendBatch(selectedEvents);
      toast.success(`Lote enviado com sucesso! Protocolo: ${response.data.protocol_number}`);
      setSelectedEvents([]);
      refetchEvents();
      refetchBatches();
    } catch (error) {
      toast.error('Erro ao enviar lote');
      console.error('Error sending batch:', error);
    } finally {
      setSendingBatch(false);
    }
  };

  const queryBatchStatus = async (protocolNumber) => {
    setQueryingStatus(protocolNumber);
    try {
      const response = await apiService.getBatchStatus(protocolNumber);
      toast.success('Status atualizado com sucesso');
      refetchEvents();
      refetchBatches();
    } catch (error) {
      toast.error('Erro ao consultar status do lote');
      console.error('Error querying batch status:', error);
    } finally {
      setQueryingStatus(null);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'PENDING':
        return <Clock className="w-4 h-4 text-yellow-500" />;
      case 'SIGNED':
        return <CheckCircle className="w-4 h-4 text-blue-500" />;
      case 'SENT':
        return <Send className="w-4 h-4 text-green-500" />;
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

  if (loadingEvents || loadingBatches) {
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
        <div className="flex items-center">
          <Package className="w-8 h-8 text-blue-600 mr-3" />
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Processamento de Lotes
            </h1>
            <p className="text-gray-600">
              Agrupe eventos assinados em lotes para envio ao eSocial
            </p>
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <FileText className="w-8 h-8 text-blue-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Eventos Prontos</p>
              <p className="text-2xl font-bold text-gray-900">{readyEvents.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <Package className="w-8 h-8 text-green-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Lotes Enviados</p>
              <p className="text-2xl font-bold text-gray-900">{batches.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <Send className="w-8 h-8 text-purple-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Eventos Enviados</p>
              <p className="text-2xl font-bold text-gray-900">{sentEvents.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <CheckCircle className="w-8 h-8 text-green-600" />
            <div className="ml-4">
              <p className="text-sm text-gray-500">Selecionados</p>
              <p className="text-2xl font-bold text-gray-900">{selectedEvents.length}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Batch Creation */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">
            Criar Novo Lote
          </h2>
          <div className="flex items-center space-x-2">
            <button
              onClick={handleSelectAll}
              className="text-sm text-blue-600 hover:text-blue-800"
            >
              {selectedEvents.length === readyEvents.length ? 'Desmarcar Todos' : 'Selecionar Todos'}
            </button>
            <button
              onClick={sendBatch}
              disabled={selectedEvents.length === 0 || sendingBatch}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white px-4 py-2 rounded-lg font-medium flex items-center"
            >
              {sendingBatch ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Enviando...
                </>
              ) : (
                <>
                  <Send className="w-4 h-4 mr-2" />
                  Enviar Lote ({selectedEvents.length})
                </>
              )}
            </button>
          </div>
        </div>

        {readyEvents.length === 0 ? (
          <div className="text-center py-8">
            <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">Nenhum evento assinado disponível para envio</p>
            <p className="text-sm text-gray-400 mt-2">
              Gere e assine eventos antes de criar lotes
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3">
                    <input
                      type="checkbox"
                      checked={selectedEvents.length === readyEvents.length && readyEvents.length > 0}
                      onChange={handleSelectAll}
                      className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                    />
                  </th>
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
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {readyEvents.map((event) => (
                  <tr key={event.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <input
                        type="checkbox"
                        checked={selectedEvents.includes(event.event_id)}
                        onChange={() => handleSelectEvent(event.event_id)}
                        className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                      />
                    </td>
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
                            {event.event_id}
                          </div>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-gray-900">
                        CPF: {formatCPF(event.event_data?.worker_cpf)}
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
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Batch History */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Histórico de Lotes
        </h2>

        {batches.length === 0 ? (
          <div className="text-center py-8">
            <Package className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">Nenhum lote enviado ainda</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Lote
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Protocolo
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Eventos
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Data de Envio
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Ações
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {batches.map((batch) => (
                  <tr key={batch.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        <Package className="w-5 h-5 text-blue-600 mr-2" />
                        <div className="text-sm font-medium text-gray-900">
                          {batch.batch_id}
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-gray-900 font-mono">
                        {batch.protocol_number}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-gray-900">
                        {batch.event_ids.length} eventos
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        {getStatusIcon(batch.status)}
                        <span className={`ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(batch.status)}`}>
                          {getStatusLabel(batch.status)}
                        </span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatDate(batch.sent_at)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <button
                        onClick={() => queryBatchStatus(batch.protocol_number)}
                        disabled={queryingStatus === batch.protocol_number}
                        className="text-blue-600 hover:text-blue-900 disabled:opacity-50"
                        title="Consultar Status"
                      >
                        {queryingStatus === batch.protocol_number ? (
                          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                        ) : (
                          <Search className="w-4 h-4" />
                        )}
                      </button>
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
          Instruções para Processamento de Lotes
        </h3>
        <div className="text-sm text-blue-800 space-y-2">
          <p>
            <strong>1.</strong> Apenas eventos assinados podem ser incluídos em lotes
          </p>
          <p>
            <strong>2.</strong> Selecione os eventos que deseja enviar em um lote
          </p>
          <p>
            <strong>3.</strong> Clique em "Enviar Lote" para transmitir ao eSocial
          </p>
          <p>
            <strong>4.</strong> Acompanhe o status do processamento no histórico
          </p>
          <p>
            <strong>5.</strong> Use "Consultar Status" para atualizar informações dos lotes
          </p>
        </div>
      </div>
    </div>
  );
};

export default BatchProcessing;