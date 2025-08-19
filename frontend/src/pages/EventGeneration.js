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
  Package,
  Save,
  Download,
  Trash2,
  X,
  Send,
  Shield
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
  const [currentEvent, setCurrentEvent] = useState(null);
  const [savingXml, setSavingXml] = useState(false);
  const [signingXml, setSigningXml] = useState('');
  const [sendingXsd, setSendingXsd] = useState('');

  const { data: workersData, isLoading: loadingWorkers } = useQuery(
    'workers',
    () => apiService.getWorkers({ limit: 1000 }),
    {
      retry: 1,
      refetchOnWindowFocus: false,
      onError: (error) => {
        console.error('Workers query error:', error);
        // Show error only once
        if (!sessionStorage.getItem('workers-error-shown')) {
          toast.error('Erro ao carregar trabalhadores');
          sessionStorage.setItem('workers-error-shown', 'true');
        }
      }
    }
  );

  const { data: eventsData, isLoading: loadingEvents, refetch: refetchEvents } = useQuery(
    'events',
    () => apiService.getEvents({ limit: 1000 }),
    {
      retry: 1,
      refetchOnWindowFocus: false,
      onError: (error) => {
        console.error('Events query error:', error);
        // Don't show toast error to avoid spam
      }
    }
  );

  // Query for worker-specific XML files
  const { data: workerFilesData, refetch: refetchWorkerFiles } = useQuery(
    ['worker-files', selectedWorker],
    () => selectedWorker ? apiService.getWorkerXmlFiles(selectedWorker) : null,
    {
      enabled: !!selectedWorker,
      retry: 1,
      refetchOnWindowFocus: false,
      onError: (error) => {
        console.error('Worker files query error:', error);
      }
    }
  );

  const workers = workersData?.data || [];
  const events = eventsData?.data || [];
  const workerFiles = workerFilesData?.data || { files: [] };

  // CPF formatting function
  const formatCPF = (cpf) => {
    if (!cpf) return '';
    const cleaned = cpf.replace(/\D/g, '');
    if (cleaned.length === 11) {
      return cleaned.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
    }
    return cpf;
  };

  const filteredWorkers = workers.filter(worker => 
    worker.labor_lawsuit && worker.labor_lawsuit.nr_proc_trab
  );

  const selectedWorkerData = workers.find(w => w.id === selectedWorker);

  const generateEvent = async (eventType, workerId) => {
    if (!workerId) {
      toast.error('Selecione um trabalhador');
      return;
    }

    setGeneratingEvent(eventType);
    try {
      const response = eventType === 'S-2500' 
        ? await apiService.generateS2500Event(workerId)
        : await apiService.generateS2501Event(workerId);

      // Set the generated event for preview
      setCurrentEvent(response.data);
      setXmlPreview(response.data.xml_content);
      
      toast.success(`Evento ${eventType} gerado com sucesso`);
      refetchEvents();
    } catch (error) {
      console.error(`Error generating ${eventType} event:`, error);
      toast.error(`Erro ao gerar evento ${eventType}`);
    } finally {
      setGeneratingEvent(null);
    }
  };

  const saveXmlFile = async () => {
    if (!currentEvent) {
      toast.error('Nenhum evento para salvar');
      return;
    }

    setSavingXml(true);
    try {
      await apiService.saveEventXml(currentEvent.id);
      toast.success('Arquivo XML salvo com sucesso');
      refetchWorkerFiles();
      
      // Automatically close XML preview window
      setXmlPreview(null);
      setCurrentEvent(null);
    } catch (error) {
      console.error('Error saving XML file:', error);
      toast.error('Erro ao salvar arquivo XML');
    } finally {
      setSavingXml(false);
    }
  };

  const downloadXmlFile = async (eventId, filename) => {
    try {
      const response = await apiService.downloadXmlFile(eventId);
      
      // Create blob and download
      const blob = new Blob([response.data], { type: 'application/xml' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success('Arquivo baixado com sucesso');
    } catch (error) {
      console.error('Error downloading XML file:', error);
      toast.error('Erro ao baixar arquivo XML');
    }
  };

  const downloadXsdFile = async (eventId, filename) => {
    try {
      const response = await apiService.downloadXsdFile(eventId);
      
      // Create blob and download
      const blob = new Blob([response.data], { type: 'application/xml' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename.replace('.xml', '.xsd');
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success('Arquivo XSD baixado com sucesso');
    } catch (error) {
      console.error('Error downloading XSD file:', error);
      toast.error('Erro ao baixar arquivo XSD');
    }
  };

  const deleteXmlFile = async (eventId, filename) => {
    if (!window.confirm(`Tem certeza que deseja excluir o arquivo ${filename}?`)) {
      return;
    }

    try {
      await apiService.deleteXmlFile(eventId);
      toast.success('Arquivo XML excluído com sucesso');
      refetchWorkerFiles();
    } catch (error) {
      console.error('Error deleting XML file:', error);
      toast.error('Erro ao excluir arquivo XML');
    }
  };

  const viewXmlContent = async (eventId) => {
    try {
      const response = await apiService.getEventXmlContent(eventId);
      setXmlPreview(response.data.xml_content);
      setCurrentEvent({ id: eventId });
    } catch (error) {
      console.error('Error fetching XML content:', error);
      toast.error('Erro ao carregar conteúdo XML');
    }
  };

  const signEvent = async (eventId) => {
    setSigningEvent(eventId);
    try {
      await apiService.signEvent(eventId);
      toast.success('Evento assinado com sucesso');
      refetchEvents();
    } catch (error) {
      console.error('Error signing event:', error);
      toast.error('Erro ao assinar evento');
    } finally {
      setSigningEvent(null);
    }
  };

  const signXmlFile = async (eventId) => {
    setSigningXml(eventId);
    try {
      await apiService.signXmlFile(eventId);
      toast.success('XML assinado com sucesso e salvo como XSD');
      refetchWorkerFiles();
    } catch (error) {
      console.error('Error signing XML file:', error);
      toast.error('Erro ao assinar arquivo XML');
    } finally {
      setSigningXml('');
    }
  };

  const sendXsdFile = async (eventId) => {
    setSendingXsd(eventId);
    try {
      await apiService.sendXsdFile(eventId);
      toast.success('XSD enviado com sucesso para eSocial');
      refetchWorkerFiles();
    } catch (error) {
      console.error('Error sending XSD file:', error);
      toast.error('Erro ao enviar arquivo XSD');
    } finally {
      setSendingXsd('');
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'PENDING': return 'bg-yellow-100 text-yellow-800';
      case 'SIGNED': return 'bg-blue-100 text-blue-800';
      case 'SENT': return 'bg-green-100 text-green-800';
      case 'REJECTED': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (loadingWorkers) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center">
          <FileText className="w-8 h-8 text-blue-600 mr-3" />
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Geração de Eventos eSocial</h1>
            <p className="text-gray-600">Gere eventos S-2500 e S-2501 para trabalhadores</p>
          </div>
        </div>
      </div>

      {/* Worker Selection */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center mb-4">
          <Users className="w-5 h-5 text-blue-600 mr-2" />
          <h2 className="text-xl font-semibold text-gray-900">Seleção de Trabalhador</h2>
        </div>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Trabalhador (apenas com processo trabalhista)
          </label>
          <select
            value={selectedWorker}
            onChange={(e) => setSelectedWorker(e.target.value)}
            className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
          >
            <option value="">Selecione um trabalhador...</option>
            {filteredWorkers.map((worker) => (
              <option key={worker.id} value={worker.id}>
                {worker.nome} - CPF: {formatCPF(worker.cpf)}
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
                <span className="ml-2">{formatCPF(selectedWorkerData.cpf)}</span>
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

            {/* Event Generation Buttons */}
            <div className="mt-4 flex flex-wrap gap-3">
              <button
                onClick={() => generateEvent('S-2500', selectedWorker)}
                disabled={generatingEvent === 'S-2500'}
                className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {generatingEvent === 'S-2500' ? (
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                ) : (
                  <Play className="w-4 h-4 mr-2" />
                )}
                Gerar S-2500
              </button>

              <button
                onClick={() => generateEvent('S-2501', selectedWorker)}
                disabled={generatingEvent === 'S-2501'}
                className="flex items-center px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {generatingEvent === 'S-2501' ? (
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                ) : (
                  <Play className="w-4 h-4 mr-2" />
                )}
                Gerar S-2501
              </button>
            </div>
          </div>
        )}
      </div>

      {/* XML Preview and Save */}
      {xmlPreview && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center">
              <FileText className="w-5 h-5 text-green-600 mr-2" />
              <h2 className="text-xl font-semibold text-gray-900">XML Gerado</h2>
            </div>
            <div className="flex gap-2">
              {currentEvent && (
                <button
                  onClick={saveXmlFile}
                  disabled={savingXml}
                  className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
                >
                  {savingXml ? (
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  ) : (
                    <Save className="w-4 h-4 mr-2" />
                  )}
                  Salvar XML
                </button>
              )}
            </div>
          </div>
          
          <div className="bg-gray-900 rounded-lg p-4 overflow-x-auto">
            <pre className="text-green-400 text-sm whitespace-pre-wrap">
              {xmlPreview}
            </pre>
          </div>
        </div>
      )}

      {/* Worker XML Files */}
      {selectedWorker && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <Package className="w-5 h-5 text-purple-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">
              Arquivos XML do Trabalhador
            </h2>
          </div>

          {workerFiles.files.length === 0 ? (
            <p className="text-gray-500 text-center py-8">
              Nenhum arquivo XML salvo para este trabalhador
            </p>
          ) : (
            <div className="space-y-3">
              {workerFiles.files.map((file) => (
                <div key={file.event_id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="flex items-center">
                        <FileText className="w-4 h-4 text-blue-600 mr-2" />
                        <span className="font-medium text-gray-900">{file.filename}</span>
                      </div>
                      <div className="flex items-center mt-1 text-sm text-gray-500">
                        <span className="mr-4">Tipo: {file.event_type}</span>
                        <span className={`px-2 py-1 rounded-full text-xs ${getStatusColor(file.status)}`}>
                          {file.status}
                        </span>
                      </div>
                      <p className="text-xs text-gray-400 mt-1">
                        Criado em: {new Date(file.created_at).toLocaleString('pt-BR')}
                      </p>
                    </div>
                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => viewXmlContent(file.event_id)}
                        className="p-2 text-blue-600 hover:bg-blue-50 rounded-md"
                        title="Visualizar XML"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => downloadXmlFile(file.event_id, file.filename)}
                        className="p-2 text-green-600 hover:bg-green-50 rounded-md"
                        title="Baixar XML"
                      >
                        <Download className="w-4 h-4" />
                      </button>
                      {(file.status === 'SIGNED' || file.status === 'SENT') && (
                        <button
                          onClick={() => downloadXsdFile(file.event_id, file.filename)}
                          className="p-2 text-indigo-600 hover:bg-indigo-50 rounded-md"
                          title="Baixar XSD"
                        >
                          <Download className="w-4 h-4" />
                        </button>
                      )}
                      {file.status === 'PENDING' && (
                        <button
                          onClick={() => signXmlFile(file.event_id)}
                          disabled={signingXml === file.event_id}
                          className="p-2 text-orange-600 hover:bg-orange-50 rounded-md disabled:opacity-50"
                          title="Assinar XML"
                        >
                          {signingXml === file.event_id ? (
                            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-orange-600"></div>
                          ) : (
                            <Shield className="w-4 h-4" />
                          )}
                        </button>
                      )}
                      {file.status === 'SIGNED' && (
                        <button
                          onClick={() => sendXsdFile(file.event_id)}
                          disabled={sendingXsd === file.event_id}
                          className="p-2 text-purple-600 hover:bg-purple-50 rounded-md disabled:opacity-50"
                          title="Enviar XSD"
                        >
                          {sendingXsd === file.event_id ? (
                            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-purple-600"></div>
                          ) : (
                            <Send className="w-4 h-4" />
                          )}
                        </button>
                      )}
                      <button
                        onClick={() => deleteXmlFile(file.event_id, file.filename)}
                        className="p-2 text-red-600 hover:bg-red-50 rounded-md"
                        title="Excluir XML"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Instructions */}
      <div className="bg-blue-50 rounded-lg p-6">
        <h3 className="font-medium text-blue-900 mb-2">Instruções</h3>
        <ul className="text-sm text-blue-800 space-y-1">
          <li>• Selecione um trabalhador que possua processo trabalhista cadastrado</li>
          <li>• Clique em "Gerar S-2500" para eventos de processo trabalhista ou "Gerar S-2501" para eventos tributários</li>
          <li>• Visualize o XML gerado e clique em "Salvar XML" para armazenar o arquivo</li>
          <li>• Gerencie os arquivos XML salvos na seção "Arquivos XML do Trabalhador"</li>
          <li>• Use "Assinar XML" para assinar digitalmente e converter para XSD (status: PENDING → SIGNED)</li>
          <li>• Use "Enviar XSD" para transmitir para eSocial e obter protocolo (status: SIGNED → SENT)</li>
          <li>• Os arquivos são salvos com o padrão: {'{cpf}'}.{'{nome}'}.{'{tipo_evento}'}.xml/.xsd</li>
        </ul>
      </div>
    </div>
  );
};

export default EventGeneration;