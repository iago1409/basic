#!/usr/bin/env python3
"""
eSocial Integration System - CPF Mock Data Generator
Creates realistic mock responses for CPF queries
"""

import json
import random
from datetime import datetime, date, timedelta

def generate_mock_cpf_responses():
    """Generate mock CPF query responses for testing"""
    
    mock_responses = {
        "success_responses": [],
        "not_found_responses": [],
        "error_responses": []
    }
    
    # Successful responses with complete data
    success_cases = [
        {
            "cpf": "12345678901",
            "nome": "João Silva Santos",
            "data_nascimento": "1985-03-15",
            "situacao_cadastral": "ATIVO",
            "vinculos_empregatícios": [
                {
                    "cnpj": "12345678000195",
                    "razao_social": "Empresa ABC Ltda",
                    "data_admissao": "2020-01-15",
                    "data_desligamento": None,
                    "situacao": "ATIVO",
                    "cargo": "Analista de Sistemas",
                    "salario": 8500.00,
                    "jornada_trabalho": "40 horas semanais"
                }
            ],
            "processos_trabalhistas": [
                {
                    "numero_processo": "0001234-12.2023.5.02.0001",
                    "data_decisao": "2023-06-15",
                    "valor_devido": 15000.00,
                    "situacao": "FINALIZADO",
                    "tribunal": "TRT 2ª Região",
                    "instancia": "1ª Instância"
                }
            ],
            "informacoes_tributarias": {
                "ano_base": "2023",
                "valor_base_calculo": 95000.00,
                "valor_imposto_devido": 8500.00,
                "situacao_regularidade": "REGULAR"
            }
        },
        {
            "cpf": "98765432109",
            "nome": "Maria Oliveira Costa",
            "data_nascimento": "1990-08-22",
            "situacao_cadastral": "ATIVO",
            "vinculos_empregatícios": [
                {
                    "cnpj": "98765432000187",
                    "razao_social": "Tecnologia XYZ S.A.",
                    "data_admissao": "2019-03-10",
                    "data_desligamento": "2023-12-31",
                    "situacao": "DESLIGADO",
                    "cargo": "Coordenadora de Projetos",
                    "salario": 12000.00,
                    "jornada_trabalho": "44 horas semanais"
                },
                {
                    "cnpj": "11223344000156",
                    "razao_social": "Inovação Digital Ltda",
                    "data_admissao": "2024-01-15",
                    "data_desligamento": None,
                    "situacao": "ATIVO",
                    "cargo": "Gerente de TI",
                    "salario": 15000.00,
                    "jornada_trabalho": "40 horas semanais"
                }
            ],
            "processos_trabalhistas": [],
            "informacoes_tributarias": {
                "ano_base": "2023",
                "valor_base_calculo": 144000.00,
                "valor_imposto_devido": 18500.00,
                "situacao_regularidade": "REGULAR"
            }
        },
        {
            "cpf": "45678912345",
            "nome": "Carlos Eduardo Ferreira",
            "data_nascimento": "1978-12-05",
            "situacao_cadastral": "ATIVO",
            "vinculos_empregatícios": [
                {
                    "cnpj": "55666777000123",
                    "razao_social": "Consultoria Empresarial Beta",
                    "data_admissao": "2015-05-20",
                    "data_desligamento": None,
                    "situacao": "ATIVO",
                    "cargo": "Consultor Sênior",
                    "salario": 18000.00,
                    "jornada_trabalho": "40 horas semanais"
                }
            ],
            "processos_trabalhistas": [
                {
                    "numero_processo": "0002345-23.2022.5.01.0003",
                    "data_decisao": "2022-11-30",
                    "valor_devido": 25000.00,
                    "situacao": "EM_ANDAMENTO",
                    "tribunal": "TRT 1ª Região",
                    "instancia": "2ª Instância"
                }
            ],
            "informacoes_tributarias": {
                "ano_base": "2023",
                "valor_base_calculo": 216000.00,
                "valor_imposto_devido": 35000.00,
                "situacao_regularidade": "PENDENCIA",
                "observacoes": "Parcelamento em andamento"
            }
        },
        {
            "cpf": "78912345678",
            "nome": "Ana Paula Rodrigues",
            "data_nascimento": "1992-04-18",
            "situacao_cadastral": "ATIVO",
            "vinculos_empregatícios": [
                {
                    "cnpj": "99887766000145",
                    "razao_social": "Desenvolvimento Software Gamma",
                    "data_admissao": "2021-08-01",
                    "data_desligamento": None,
                    "situacao": "ATIVO",
                    "cargo": "Desenvolvedora Full Stack",
                    "salario": 9500.00,
                    "jornada_trabalho": "40 horas semanais"
                }
            ],
            "processos_trabalhistas": [],
            "informacoes_tributarias": {
                "ano_base": "2023",
                "valor_base_calculo": 114000.00,
                "valor_imposto_devido": 12000.00,
                "situacao_regularidade": "REGULAR"
            }
        },
        {
            "cpf": "32165498732",
            "nome": "Roberto Almeida Lima",
            "data_nascimento": "1982-09-30",
            "situacao_cadastral": "ATIVO",
            "vinculos_empregatícios": [
                {
                    "cnpj": "12398765000134",
                    "razao_social": "Indústria Metal Delta",
                    "data_admissao": "2010-02-15",
                    "data_desligamento": "2023-08-31",
                    "situacao": "DESLIGADO",
                    "cargo": "Supervisor de Produção",
                    "salario": 7800.00,
                    "jornada_trabalho": "44 horas semanais"
                }
            ],
            "processos_trabalhistas": [
                {
                    "numero_processo": "0003456-34.2023.5.03.0002",
                    "data_decisao": "2023-09-15",
                    "valor_devido": 35000.00,
                    "situacao": "FINALIZADO",
                    "tribunal": "TRT 3ª Região",
                    "instancia": "1ª Instância"
                }
            ],
            "informacoes_tributarias": {
                "ano_base": "2023",
                "valor_base_calculo": 93600.00,
                "valor_imposto_devido": 8200.00,
                "situacao_regularidade": "REGULAR"
            }
        }
    ]
    
    # Not found responses
    not_found_cases = [
        {
            "cpf": "11111111111",
            "message": "CPF não encontrado nos registros do eSocial",
            "codigo_retorno": "404",
            "data_consulta": datetime.now().isoformat()
        },
        {
            "cpf": "22222222222",
            "message": "CPF não possui vínculos empregatícios registrados",
            "codigo_retorno": "404",
            "data_consulta": datetime.now().isoformat()
        },
        {
            "cpf": "33333333333",
            "message": "CPF não localizado na base de dados",
            "codigo_retorno": "404",
            "data_consulta": datetime.now().isoformat()
        }
    ]
    
    # Error responses
    error_cases = [
        {
            "cpf": "00000000000",
            "error": "CPF inválido",
            "error_code": "INVALID_CPF",
            "message": "O CPF fornecido não possui formato válido",
            "data_consulta": datetime.now().isoformat()
        },
        {
            "cpf": "99999999999",
            "error": "Serviço temporariamente indisponível",
            "error_code": "SERVICE_UNAVAILABLE",
            "message": "O webservice do eSocial está temporariamente indisponível",
            "data_consulta": datetime.now().isoformat()
        },
        {
            "cpf": "88888888888",
            "error": "Timeout na consulta",
            "error_code": "TIMEOUT",
            "message": "Tempo limite excedido para consulta no eSocial",
            "data_consulta": datetime.now().isoformat()
        },
        {
            "cpf": "77777777777",
            "error": "Credenciais inválidas",
            "error_code": "INVALID_CREDENTIALS",
            "message": "As credenciais fornecidas para acesso ao eSocial são inválidas",
            "data_consulta": datetime.now().isoformat()
        }
    ]
    
    mock_responses["success_responses"] = success_cases
    mock_responses["not_found_responses"] = not_found_cases
    mock_responses["error_responses"] = error_cases
    
    return mock_responses

def create_cpf_test_scenarios():
    """Create specific test scenarios for CPF queries"""
    
    test_scenarios = {
        "cenarios_teste": {
            "success": {
                "description": "CPFs que retornam dados completos",
                "cpfs": [
                    {
                        "cpf": "12345678901",
                        "expected": "Trabalhador com vínculo ativo e processo trabalhista finalizado"
                    },
                    {
                        "cpf": "98765432109", 
                        "expected": "Trabalhador com múltiplos vínculos (um desligado, um ativo)"
                    },
                    {
                        "cpf": "45678912345",
                        "expected": "Trabalhador com processo trabalhista em andamento e pendência tributária"
                    },
                    {
                        "cpf": "78912345678",
                        "expected": "Trabalhador sem processos trabalhistas, situação regular"
                    },
                    {
                        "cpf": "32165498732",
                        "expected": "Trabalhador desligado com processo trabalhista finalizado"
                    }
                ]
            },
            "not_found": {
                "description": "CPFs que não são encontrados",
                "cpfs": [
                    {
                        "cpf": "11111111111",
                        "expected": "CPF não encontrado nos registros"
                    },
                    {
                        "cpf": "22222222222",
                        "expected": "CPF sem vínculos empregatícios"
                    },
                    {
                        "cpf": "33333333333",
                        "expected": "CPF não localizado na base"
                    }
                ]
            },
            "error": {
                "description": "CPFs que geram erros do sistema",
                "cpfs": [
                    {
                        "cpf": "00000000000",
                        "expected": "CPF inválido"
                    },
                    {
                        "cpf": "99999999999",
                        "expected": "Serviço indisponível"
                    },
                    {
                        "cpf": "88888888888",
                        "expected": "Timeout na consulta"
                    },
                    {
                        "cpf": "77777777777",
                        "expected": "Credenciais inválidas"
                    }
                ]
            }
        },
        "instrucoes_teste": {
            "1": "Acesse a aplicação em http://localhost:3000",
            "2": "Navegue para 'Consultar CPF'",
            "3": "Digite um dos CPFs de teste listados acima",
            "4": "Observe o resultado esperado para cada cenário",
            "5": "Teste diferentes cenários para validar o comportamento da aplicação"
        }
    }
    
    return test_scenarios

def save_mock_data_files():
    """Save mock data to JSON files for reference"""
    
    # Generate mock responses
    mock_responses = generate_mock_cpf_responses()
    
    # Create test scenarios
    test_scenarios = create_cpf_test_scenarios()
    
    # Save mock responses
    with open('/app/mock_data/cpf_responses.json', 'w', encoding='utf-8') as f:
        json.dump(mock_responses, f, indent=2, ensure_ascii=False, default=str)
    
    # Save test scenarios
    with open('/app/mock_data/cpf_test_scenarios.json', 'w', encoding='utf-8') as f:
        json.dump(test_scenarios, f, indent=2, ensure_ascii=False, default=str)
    
    print("✓ Mock data files created:")
    print("  - /app/mock_data/cpf_responses.json")
    print("  - /app/mock_data/cpf_test_scenarios.json")

def print_test_instructions():
    """Print instructions for testing CPF queries"""
    
    print("\n" + "="*60)
    print("🧪 CPF QUERY TESTING INSTRUCTIONS")
    print("="*60)
    
    print("\n📋 Test Scenarios:")
    print("\n✅ SUCCESS Cases (Return Complete Data):")
    success_cpfs = [
        ("12345678901", "João Silva Santos - Ativo com processo finalizado"),
        ("98765432109", "Maria Oliveira Costa - Múltiplos vínculos"),
        ("45678912345", "Carlos Eduardo Ferreira - Processo em andamento"),
        ("78912345678", "Ana Paula Rodrigues - Sem processos"),
        ("32165498732", "Roberto Almeida Lima - Desligado com processo")
    ]
    
    for cpf, description in success_cpfs:
        print(f"   {cpf} - {description}")
    
    print("\n❌ NOT FOUND Cases:")
    not_found_cpfs = [
        ("11111111111", "CPF não encontrado"),
        ("22222222222", "Sem vínculos empregatícios"),
        ("33333333333", "Não localizado na base")
    ]
    
    for cpf, description in not_found_cpfs:
        print(f"   {cpf} - {description}")
    
    print("\n⚠️  ERROR Cases:")
    error_cpfs = [
        ("00000000000", "CPF inválido"),
        ("99999999999", "Serviço indisponível"),
        ("88888888888", "Timeout na consulta"),
        ("77777777777", "Credenciais inválidas")
    ]
    
    for cpf, description in error_cpfs:
        print(f"   {cpf} - {description}")
    
    print("\n🔧 How to Test:")
    print("1. Access the application at http://localhost:3000")
    print("2. Navigate to 'Consultar CPF'")
    print("3. Try the CPFs listed above")
    print("4. Observe the different response types")
    print("5. Check the response data structure and content")
    
    print("\n📊 Expected Response Structure:")
    print("""
Success Response:
{
  "cpf": "12345678901",
  "nome": "João Silva Santos",
  "data_nascimento": "1985-03-15",
  "situacao_cadastral": "ATIVO",
  "vinculos_empregatícios": [...],
  "processos_trabalhistas": [...],
  "informacoes_tributarias": {...}
}

Not Found Response:
{
  "cpf": "11111111111",
  "message": "CPF não encontrado nos registros do eSocial",
  "codigo_retorno": "404"
}

Error Response:
{
  "cpf": "00000000000",
  "error": "CPF inválido",
  "error_code": "INVALID_CPF",
  "message": "O CPF fornecido não possui formato válido"
}
    """)

def main():
    """Main function to create mock data"""
    
    print("🧪 eSocial CPF Mock Data Generator")
    print("=" * 40)
    
    # Create mock_data directory
    import os
    os.makedirs('/app/mock_data', exist_ok=True)
    
    # Save mock data files
    save_mock_data_files()
    
    # Print test instructions
    print_test_instructions()
    
    print("\n✅ CPF mock data generation completed!")
    print("📁 Mock data files saved in /app/mock_data/")

if __name__ == "__main__":
    main()