import React, { useState, useEffect } from 'react';
import { useForm, useFieldArray } from 'react-hook-form';
import { useNavigate, useParams } from 'react-router-dom';
import { useQuery } from 'react-query';
import { Save, X, Plus, Trash2, User, Home, FileText, Phone, Briefcase, Gavel, Calculator } from 'lucide-react';
import { apiService } from '../utils/api';
import toast from 'react-hot-toast';

const WorkerForm = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const isEditing = Boolean(id);
  const [activeTab, setActiveTab] = useState('personal');

  const {
    register,
    handleSubmit,
    control,
    formState: { errors },
    setValue,
    watch,
    reset
  } = useForm({
    defaultValues: {
      nome: '',
      cpf: '',
      nis: '',
      email: '',
      telefone: '',
      data_nascimento: '',
      endereco: {
        logradouro: '',
        bairro: '',
        cidade: '',
        uf: '',
        cep: ''
      },
      labor_lawsuit: {
        nr_proc_trab: '',
        dt_decisao: '',
        valor_devido: 0,
        dt_nascimento: '',
        valor_remuneracao: 0,
        ind_simples: '1'
      },
      tax_information: {
        ano_base: '',
        valor_base_calculo: 0,
        valor_imposto_devido: 0,
        data_apuracao: ''
      }
    }
  });

  // Load worker data if editing
  const { data: workerData, isLoading } = useQuery(
    ['worker', id],
    () => apiService.getWorker(id),
    {
      enabled: isEditing,
      onSuccess: (data) => {
        reset(data.data);
      }
    }
  );

  const tabs = [
    { id: 'personal', name: 'Dados Pessoais', icon: User },
    { id: 'address', name: 'Endereço', icon: Home },
    { id: 'contact', name: 'Contato', icon: Phone },
    { id: 'lawsuit', name: 'Processo', icon: Gavel },
    { id: 'tax', name: 'Tributário', icon: Calculator }
  ];

  const onSubmit = async (data) => {
    try {
      if (isEditing) {
        await apiService.updateWorker(id, data);
        toast.success('Trabalhador atualizado com sucesso');
      } else {
        await apiService.createWorker(data);
        toast.success('Trabalhador criado com sucesso');
      }
      navigate('/workers');
    } catch (error) {
      toast.error('Erro ao salvar trabalhador');
      console.error('Error saving worker:', error);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {isEditing ? 'Editar Trabalhador' : 'Novo Trabalhador'}
            </h1>
            <p className="text-gray-600">
              {isEditing ? 'Atualize as informações do trabalhador' : 'Cadastre um novo trabalhador'}
            </p>
          </div>
          <button
            onClick={() => navigate('/workers')}
            className="text-gray-500 hover:text-gray-700"
          >
            <X className="w-6 h-6" />
          </button>
        </div>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Tabs */}
        <div className="bg-white rounded-lg shadow">
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8 px-6" aria-label="Tabs">
              {tabs.map((tab) => {
                const Icon = tab.icon;
                return (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => setActiveTab(tab.id)}
                    className={`${
                      activeTab === tab.id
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
            {/* Personal Data Tab */}
            {activeTab === 'personal' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Dados Pessoais</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Nome Completo *
                    </label>
                    <input
                      type="text"
                      {...register('nome', { required: 'Nome é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                    {errors.nome && (
                      <p className="mt-1 text-sm text-red-600">{errors.nome.message}</p>
                    )}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      CPF *
                    </label>
                    <input
                      type="text"
                      {...register('cpf', { required: 'CPF é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="12345678901"
                    />
                    {errors.cpf && (
                      <p className="mt-1 text-sm text-red-600">{errors.cpf.message}</p>
                    )}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      NIS/PIS
                    </label>
                    <input
                      type="text"
                      {...register('nis')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Data de Nascimento *
                    </label>
                    <input
                      type="date"
                      {...register('data_nascimento', { required: 'Data de nascimento é obrigatória' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                    {errors.data_nascimento && (
                      <p className="mt-1 text-sm text-red-600">{errors.data_nascimento.message}</p>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* Address Tab */}
            {activeTab === 'address' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Endereço</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Tipo de Logradouro *
                    </label>
                    <select
                      {...register('address.tpLograd', { required: 'Tipo de logradouro é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="R">Rua</option>
                      <option value="AV">Avenida</option>
                      <option value="AL">Alameda</option>
                      <option value="EST">Estrada</option>
                      <option value="ROD">Rodovia</option>
                      <option value="PC">Praça</option>
                      <option value="TV">Travessa</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Logradouro *
                    </label>
                    <input
                      type="text"
                      {...register('address.dscLograd', { required: 'Logradouro é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Número *
                    </label>
                    <input
                      type="text"
                      {...register('address.nrLograd', { required: 'Número é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Complemento
                    </label>
                    <input
                      type="text"
                      {...register('address.complemento')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Bairro
                    </label>
                    <input
                      type="text"
                      {...register('address.bairro')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      CEP *
                    </label>
                    <input
                      type="text"
                      {...register('address.cep', { required: 'CEP é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="01310100"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Código do Município *
                    </label>
                    <input
                      type="text"
                      {...register('address.codMunic', { required: 'Código do município é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="3550308"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      UF *
                    </label>
                    <input
                      type="text"
                      {...register('address.uf', { required: 'UF é obrigatória' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="SP"
                      maxLength="2"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Documents Tab */}
            {activeTab === 'documents' && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-medium text-gray-900">Documentos</h3>
                  <button
                    type="button"
                    onClick={addDocument}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-3 py-2 rounded-md text-sm font-medium flex items-center"
                  >
                    <Plus className="w-4 h-4 mr-1" />
                    Adicionar Documento
                  </button>
                </div>
                {documentFields.map((field, index) => (
                  <div key={field.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-4">
                      <h4 className="font-medium text-gray-900">Documento {index + 1}</h4>
                      <button
                        type="button"
                        onClick={() => removeDocument(index)}
                        className="text-red-600 hover:text-red-800"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          Tipo de Documento
                        </label>
                        <select
                          {...register(`documents.${index}.tp_doc`)}
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                        >
                          <option value="1">RG</option>
                          <option value="2">CNH</option>
                          <option value="3">Passaporte</option>
                          <option value="4">Carteira de Trabalho</option>
                        </select>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          Número do Documento
                        </label>
                        <input
                          type="text"
                          {...register(`documents.${index}.nr_doc`)}
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          Órgão Emissor
                        </label>
                        <input
                          type="text"
                          {...register(`documents.${index}.orgao_emissor`)}
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          Data de Emissão
                        </label>
                        <input
                          type="date"
                          {...register(`documents.${index}.dt_emissao`)}
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                        />
                      </div>
                    </div>
                  </div>
                ))}
                {documentFields.length === 0 && (
                  <div className="text-center py-8">
                    <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-500">Nenhum documento cadastrado</p>
                  </div>
                )}
              </div>
            )}

            {/* Contact Tab */}
            {activeTab === 'contact' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Contato</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Telefone Principal
                    </label>
                    <input
                      type="text"
                      {...register('contact.fonePrinc')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="11987654321"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Telefone Alternativo
                    </label>
                    <input
                      type="text"
                      {...register('contact.foneAlternat')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="1134567890"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Email Principal
                    </label>
                    <input
                      type="email"
                      {...register('contact.emailPrinc')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Email Alternativo
                    </label>
                    <input
                      type="email"
                      {...register('contact.emailAlternat')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Employment Tab */}
            {activeTab === 'employment' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Dados Trabalhistas</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Código do Cargo *
                    </label>
                    <input
                      type="text"
                      {...register('employment_data.cod_cargo', { required: 'Código do cargo é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="410105"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Código da Função
                    </label>
                    <input
                      type="text"
                      {...register('employment_data.cod_funcao')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Código da Lotação *
                    </label>
                    <input
                      type="text"
                      {...register('employment_data.cod_lotacao', { required: 'Código da lotação é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="001"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Tipo de Regime Trabalhista *
                    </label>
                    <select
                      {...register('employment_data.tp_regime_trab', { required: 'Tipo de regime é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="1">CLT</option>
                      <option value="2">Estatutário</option>
                      <option value="3">Temporário</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Data de Início do Exercício *
                    </label>
                    <input
                      type="date"
                      {...register('employment_data.dt_ini_exerc', { required: 'Data de início é obrigatória' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor do Salário *
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('employment_data.vr_salario', { required: 'Valor do salário é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="3500.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Unidade de Salário Fixo *
                    </label>
                    <select
                      {...register('employment_data.und_sal_fixo', { required: 'Unidade de salário é obrigatória' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="1">Por Hora</option>
                      <option value="2">Por Dia</option>
                      <option value="3">Por Semana</option>
                      <option value="4">Por Quinzena</option>
                      <option value="5">Por Mês</option>
                      <option value="6">Por Tarefa</option>
                      <option value="7">Não se Aplica</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Descrição do Salário Variável
                    </label>
                    <input
                      type="text"
                      {...register('employment_data.dsc_sal_var')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Lawsuit Tab */}
            {activeTab === 'lawsuit' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Processo Trabalhista (S-2500)</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Tipo de Tribunal
                    </label>
                    <select
                      {...register('labor_lawsuit.tp_trib')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="">Selecione...</option>
                      <option value="1">Tribunal Regional do Trabalho</option>
                      <option value="2">Tribunal Superior do Trabalho</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Número do Processo
                    </label>
                    <input
                      type="text"
                      {...register('labor_lawsuit.nr_proc_trab')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="0001234-56.2023.5.02.0001"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Data da Sentença
                    </label>
                    <input
                      type="date"
                      {...register('labor_lawsuit.dt_sent')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      UF da Vara Trabalhista
                    </label>
                    <input
                      type="text"
                      {...register('labor_lawsuit.uf_vara_trab')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="SP"
                      maxLength="2"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Código do Município da Vara
                    </label>
                    <input
                      type="text"
                      {...register('labor_lawsuit.cod_munic_vara_trab')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="3550308"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Identificador da Vara
                    </label>
                    <input
                      type="text"
                      {...register('labor_lawsuit.id_vara_trab')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="0001"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Tax Tab */}
            {activeTab === 'tax' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Informações Tributárias (S-2501)</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Período de Referência
                    </label>
                    <input
                      type="text"
                      {...register('labor_lawsuit_tax.per_ref')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="2023-06"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Indicativo de Retenção
                    </label>
                    <select
                      {...register('labor_lawsuit_tax.ind_ret')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="">Selecione...</option>
                      <option value="1">Retenção</option>
                      <option value="2">Não Retenção</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor CS Empregado
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit_tax.vr_cs_seg_empregado')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="280.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor CS Empregador
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit_tax.vr_cs_seg_empregador')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="700.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor Descontado CP
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit_tax.vr_desc_cp')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="280.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor CP Calculado
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit_tax.vr_cp_calc')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="280.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor Descontado IRRF
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit_tax.vr_desc_ir')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="150.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor IRRF Calculado
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit_tax.vr_ir_calc')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="150.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor FGTS
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit_tax.vr_fgts')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="280.00"
                    />
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Actions */}
        <div className="flex justify-end space-x-3">
          <button
            type="button"
            onClick={() => navigate('/workers')}
            className="bg-gray-300 hover:bg-gray-400 text-gray-800 font-medium py-2 px-4 rounded-lg"
          >
            Cancelar
          </button>
          <button
            type="submit"
            className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg flex items-center"
          >
            <Save className="w-4 h-4 mr-2" />
            {isEditing ? 'Atualizar' : 'Salvar'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default WorkerForm;