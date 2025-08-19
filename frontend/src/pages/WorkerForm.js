import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { useNavigate, useParams } from 'react-router-dom';
import { useQuery } from 'react-query';
import { Save, X, User, Home, Phone, Briefcase, Gavel, Calculator } from 'lucide-react';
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
    formState: { errors },
    setValue,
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
      labor_data: {
        cargo: '',
        setor: '',
        data_admissao: '',
        data_demissao: '',
        salario_base: 0,
        tipo_contrato: 'CLT',
        carga_horaria: 40,
        situacao: 'ATIVO'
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
        const worker = data.data;
        reset({
          nome: worker.nome || '',
          cpf: worker.cpf || '',
          nis: worker.nis || '',
          email: worker.email || '',
          telefone: worker.telefone || '',
          data_nascimento: worker.data_nascimento || '',
          endereco: {
            logradouro: worker.endereco?.logradouro || '',
            bairro: worker.endereco?.bairro || '',
            cidade: worker.endereco?.cidade || '',
            uf: worker.endereco?.uf || '',
            cep: worker.endereco?.cep || ''
          },
          labor_lawsuit: {
            nr_proc_trab: worker.labor_lawsuit?.nr_proc_trab || '',
            dt_decisao: worker.labor_lawsuit?.dt_decisao || '',
            valor_devido: worker.labor_lawsuit?.valor_devido || 0,
            dt_nascimento: worker.labor_lawsuit?.dt_nascimento || worker.data_nascimento || '',
            valor_remuneracao: worker.labor_lawsuit?.valor_remuneracao || 0,
            ind_simples: worker.labor_lawsuit?.ind_simples || '1'
          },
          tax_information: {
            ano_base: worker.tax_information?.ano_base || '',
            valor_base_calculo: worker.tax_information?.valor_base_calculo || 0,
            valor_imposto_devido: worker.tax_information?.valor_imposto_devido || 0,
            data_apuracao: worker.tax_information?.data_apuracao || ''
          }
        });
      }
    }
  );

  const tabs = [
    { id: 'personal', name: 'Dados Pessoais', icon: User },
    { id: 'address', name: 'Endereço', icon: Home },
    { id: 'contact', name: 'Contato', icon: Phone },
    { id: 'labor', name: 'Dados Trabalhistas', icon: Briefcase },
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
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700">
                      Logradouro *
                    </label>
                    <input
                      type="text"
                      {...register('endereco.logradouro', { required: 'Logradouro é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="Rua das Flores, 123"
                    />
                    {errors.endereco?.logradouro && (
                      <p className="mt-1 text-sm text-red-600">{errors.endereco.logradouro.message}</p>
                    )}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Bairro
                    </label>
                    <input
                      type="text"
                      {...register('endereco.bairro')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Cidade *
                    </label>
                    <input
                      type="text"
                      {...register('endereco.cidade', { required: 'Cidade é obrigatória' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                    {errors.endereco?.cidade && (
                      <p className="mt-1 text-sm text-red-600">{errors.endereco.cidade.message}</p>
                    )}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      UF *
                    </label>
                    <input
                      type="text"
                      {...register('endereco.uf', { required: 'UF é obrigatória' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="SP"
                      maxLength="2"
                    />
                    {errors.endereco?.uf && (
                      <p className="mt-1 text-sm text-red-600">{errors.endereco.uf.message}</p>
                    )}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      CEP *
                    </label>
                    <input
                      type="text"
                      {...register('endereco.cep', { required: 'CEP é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="01310100"
                    />
                    {errors.endereco?.cep && (
                      <p className="mt-1 text-sm text-red-600">{errors.endereco.cep.message}</p>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* Contact Tab */}
            {activeTab === 'contact' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Contato</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Telefone
                    </label>
                    <input
                      type="text"
                      {...register('telefone')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="11987654321"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Email *
                    </label>
                    <input
                      type="email"
                      {...register('email', { required: 'Email é obrigatório' })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                    {errors.email && (
                      <p className="mt-1 text-sm text-red-600">{errors.email.message}</p>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* Labor Data Tab */}
            {activeTab === 'labor' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Dados Trabalhistas</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Cargo
                    </label>
                    <input
                      type="text"
                      {...register('labor_data.cargo')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="Analista de Sistemas"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Setor
                    </label>
                    <input
                      type="text"
                      {...register('labor_data.setor')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="Tecnologia da Informação"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Data de Admissão
                    </label>
                    <input
                      type="date"
                      {...register('labor_data.data_admissao')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Data de Demissão
                    </label>
                    <input
                      type="date"
                      {...register('labor_data.data_demissao')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Salário Base
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_data.salario_base', { valueAsNumber: true })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="5000.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Tipo de Contrato
                    </label>
                    <select
                      {...register('labor_data.tipo_contrato')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="CLT">CLT</option>
                      <option value="PJ">Pessoa Jurídica</option>
                      <option value="ESTAGIO">Estágio</option>
                      <option value="TERCEIRIZADO">Terceirizado</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Carga Horária Semanal
                    </label>
                    <input
                      type="number"
                      {...register('labor_data.carga_horaria', { valueAsNumber: true })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="40"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Situação
                    </label>
                    <select
                      {...register('labor_data.situacao')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="ATIVO">Ativo</option>
                      <option value="INATIVO">Inativo</option>
                      <option value="LICENCA">Licença</option>
                      <option value="DEMITIDO">Demitido</option>
                    </select>
                  </div>
                </div>
              </div>
            )}

            {/* Lawsuit Tab */}
            {activeTab === 'lawsuit' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Processo Trabalhista</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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
                      Data da Decisão
                    </label>
                    <input
                      type="date"
                      {...register('labor_lawsuit.dt_decisao')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor Devido
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit.valor_devido')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="15000.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor da Remuneração
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('labor_lawsuit.valor_remuneracao')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="3500.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Indicativo Simples
                    </label>
                    <select
                      {...register('labor_lawsuit.ind_simples')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    >
                      <option value="1">Sim</option>
                      <option value="2">Não</option>
                    </select>
                  </div>
                </div>
              </div>
            )}

            {/* Tax Tab */}
            {activeTab === 'tax' && (
              <div className="space-y-4">
                <h3 className="text-lg font-medium text-gray-900">Informações Tributárias</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Ano Base
                    </label>
                    <input
                      type="text"
                      {...register('tax_information.ano_base')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="2023"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor Base de Cálculo
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('tax_information.valor_base_calculo')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="95000.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Valor Imposto Devido
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      {...register('tax_information.valor_imposto_devido')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                      placeholder="8500.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Data de Apuração
                    </label>
                    <input
                      type="date"
                      {...register('tax_information.data_apuracao')}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                    />
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Submit Button */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex justify-end space-x-4">
            <button
              type="button"
              onClick={() => navigate('/workers')}
              className="px-6 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              Cancelar
            </button>
            <button
              type="submit"
              className="px-6 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 flex items-center"
            >
              <Save className="w-4 h-4 mr-2" />
              {isEditing ? 'Atualizar' : 'Salvar'}
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};

export default WorkerForm;