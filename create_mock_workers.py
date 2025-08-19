#!/usr/bin/env python3
"""
eSocial Integration System - Mock Workers Generator
Updated for compatibility with stable dependencies
"""
import requests
import json
import sys
from datetime import datetime

# Backend URL configuration
BACKEND_URL = "http://localhost:8001"

def create_worker_data():
    """Generate comprehensive mock worker data"""
    workers = [
        {
            "nome": "Ana Carolina Ferreira Silva",
            "cpf": "11111111111",
            "nis": "17033259510",
            "email": "ana.ferreira@email.com",
            "telefone": "11987654321",
            "data_nascimento": "1988-05-12",
            "endereco": {
                "logradouro": "Rua Augusta, 1500",
                "bairro": "Consolação",
                "cidade": "São Paulo",
                "uf": "SP",
                "cep": "01305100"
            },
            "labor_lawsuit": {
                "nr_proc_trab": "0001111-11.2023.5.02.0001",
                "dt_decisao": "2023-08-15",
                "valor_devido": 18500.0,
                "dt_nascimento": "1988-05-12",
                "valor_remuneracao": 4200.0,
                "ind_simples": "1"
            },
            "tax_information": {
                "ano_base": "2023",
                "valor_base_calculo": 105000.0,
                "valor_imposto_devido": 9200.0,
                "data_apuracao": "2023-12-31"
            },
            "labor_data": {
                "cargo": "Analista de Sistemas",
                "setor": "Tecnologia",
                "data_admissao": "2020-03-15",
                "salario_base": 4200.0,
                "tipo_contrato": "CLT",
                "carga_horaria": 40,
                "situacao": "ATIVO"
            }
        },
        {
            "nome": "Bruno Santos Oliveira",
            "cpf": "22222222222",
            "nis": "17033259520",
            "email": "bruno.santos@email.com",
            "telefone": "21987654321",
            "data_nascimento": "1992-03-20",
            "endereco": {
                "logradouro": "Avenida Atlântica, 2500",
                "bairro": "Copacabana",
                "cidade": "Rio de Janeiro",
                "uf": "RJ",
                "cep": "22070000"
            },
            "labor_lawsuit": {
                "nr_proc_trab": "0002222-22.2023.5.01.0001",
                "dt_decisao": "2023-09-10",
                "valor_devido": 22000.0,
                "dt_nascimento": "1992-03-20",
                "valor_remuneracao": 3800.0,
                "ind_simples": "1"
            },
            "tax_information": {
                "ano_base": "2023",
                "valor_base_calculo": 89000.0,
                "valor_imposto_devido": 7800.0,
                "data_apuracao": "2023-12-31"
            },
            "labor_data": {
                "cargo": "Desenvolvedor Frontend",
                "setor": "Desenvolvimento",
                "data_admissao": "2021-07-10",
                "salario_base": 3800.0,
                "tipo_contrato": "CLT",
                "carga_horaria": 40,
                "situacao": "ATIVO"
            }
        }
    ]
    
    return workers

def main():
    """Main execution function"""
    print("🚀 Creating mock workers with compatible data structure...")
    print("=" * 54)
    
    workers_data = create_worker_data()
    
    created_count = 0
    failed_count = 0
    
    for worker in workers_data:
        try:
            response = requests.post(f"{BACKEND_URL}/api/workers", json=worker, timeout=10)
            
            if response.status_code == 200:
                created_count += 1
                print(f"✅ Created: {worker['nome']}")
            else:
                failed_count += 1
                print(f"❌ Failed: {worker['nome']} - Status: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            failed_count += 1
            print(f"❌ Network error for {worker['nome']}: {str(e)}")
        except Exception as e:
            failed_count += 1
            print(f"❌ Unexpected error for {worker['nome']}: {str(e)}")
    
    print("=" * 54)
    print(f"📊 Summary:")
    print(f"   ✅ Created: {created_count} workers")
    print(f"   ❌ Failed: {failed_count} workers")
    print(f"   📋 Total attempted: {len(workers_data)} workers")
    print("")
    
    if created_count > 0:
        print("🎉 Mock workers created successfully!")
        print("   You can now test the search functionality with various names and CPFs.")
    else:
        print("⚠️  No workers were created. Please check if the backend is running.")
        print("   Backend should be accessible at: http://localhost:8001")
        sys.exit(1)

if __name__ == "__main__":
    main()
