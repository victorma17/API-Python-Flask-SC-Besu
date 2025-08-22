#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para compilar el Smart Contract SimpleStorage y generar ABI y bytecode
"""

import json
import os
import subprocess
import sys

def check_solc():
    """Verifica si solc está instalado"""
    try:
        result = subprocess.run(['solc', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"Solc encontrado: {result.stdout.strip()}")
            return True
        else:
            print("Solc no está funcionando correctamente")
            return False
    except FileNotFoundError:
        print("Solc no está instalado")
        print("Instala Solidity compiler:")
        print("  Ubuntu/Debian: sudo apt-get install solc")
        print("  macOS: brew install solidity")
        print("  Windows: Descarga desde https://solidity.readthedocs.io/")
        return False

def compile_contract():
    """Compila el contrato SimpleStorage.sol"""
    
    contract_file = 'SimpleStorage.sol'
    
    if not os.path.exists(contract_file):
        print(f"❌ Error: No se encontró {contract_file}")
        return False
    
    print(f"Compilando {contract_file}...")
    
    try:
        # Compilar el contrato
        cmd = [
            'solc',
            '--optimize',
            '--evm-version', 'istanbul',
            '--combined-json', 'abi,bin',
            contract_file
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"Error de compilación: {result.stderr}")
            return False
        
        # Parsear la salida JSON
        output = json.loads(result.stdout)
        
        if 'contracts' not in output:
            print("Error: Formato de salida inesperado")
            return False
        
        # Obtener el contrato SimpleStorage (puede venir como 'SimpleStorage' o 'SimpleStorage.sol:SimpleStorage')
        contracts = output['contracts']
        target_key = None
        for key in contracts.keys():
            if key == 'SimpleStorage' or key.endswith(':SimpleStorage'):
                target_key = key
                break
        if target_key is None:
            print("Error: No se encontró el contrato SimpleStorage")
            return False
        contract_data = contracts[target_key]
        
        # Extraer ABI y bytecode
        abi = contract_data['abi']
        # En --combined-json, el ABI suele venir como string JSON; parsearlo si es necesario
        if isinstance(abi, str):
            try:
                abi = json.loads(abi)
            except Exception:
                pass
        bytecode = contract_data['bin']
        # Asegurar prefijo 0x para compatibilidad con web3
        if isinstance(bytecode, str) and not bytecode.startswith('0x'):
            bytecode = '0x' + bytecode
        
        # Guardar ABI
        with open('contract_abi.json', 'w') as f:
            json.dump(abi, f, indent=2)
        print("ABI guardado en contract_abi.json")
        
        # Guardar bytecode
        with open('contract_bytecode.json', 'w') as f:
            json.dump(bytecode, f)
        print("Bytecode guardado en contract_bytecode.json")
        
        # Mostrar información del contrato
        print(f"\nInformacion del contrato SimpleStorage:")
        print(f"   Funciones: {len([item for item in abi if item['type'] == 'function'])}")
        print(f"   Eventos: {len([item for item in abi if item['type'] == 'event'])}")
        print(f"   Constructor: {'Sí' if any(item['type'] == 'constructor' for item in abi) else 'No'}")
        
        return True
        
    except json.JSONDecodeError as e:
        print(f"Error al parsear JSON: {e}")
        return False
    except Exception as e:
        print(f"Error inesperado: {e}")
        return False

def create_contract_info():
    """Crea un archivo con información del contrato"""
    
    info = {
        "contract_name": "SimpleStorage",
        "description": "Contrato simple para almacenar y recuperar un valor numérico",
        "functions": {
            "getValue": {
                "type": "view",
                "description": "Obtiene el valor almacenado actualmente",
                "parameters": [],
                "returns": ["uint256"]
            },
            "setValue": {
                "type": "transaction",
                "description": "Establece un nuevo valor",
                "parameters": ["uint256 newValue"],
                "returns": []
            },
            "incrementValue": {
                "type": "transaction",
                "description": "Incrementa el valor en 1",
                "parameters": [],
                "returns": []
            },
            "decrementValue": {
                "type": "transaction",
                "description": "Decrementa el valor en 1",
                "parameters": [],
                "returns": []
            }
        },
        "events": {
            "ValueUpdated": {
                "description": "Emitido cuando se actualiza el valor",
                "parameters": ["uint256 newValue", "address indexed sender"]
            }
        },
        "constructor": {
            "description": "Inicializa el contrato con un valor",
            "parameters": ["uint256 initialValue"]
        }
    }
    
    with open('contract_info.json', 'w') as f:
        json.dump(info, f, indent=2)
    
    print("Información del contrato guardada en contract_info.json")

def main():
    """Función principal"""
    print("Compilador de Smart Contract SimpleStorage")
    print("=" * 50)
    
    # Verificar solc
    if not check_solc():
        sys.exit(1)
    
    # Compilar contrato
    if compile_contract():
        print("\nCompilación exitosa")
        
        # Crear archivo de información
        create_contract_info()
        
        print("\nArchivos generados:")
        print("   contract_abi.json - ABI del contrato")
        print("   contract_bytecode.json - Bytecode del contrato")
        print("   contract_info.json - Información del contrato")
        
        print("\nAhora puedes desplegar el contrato usando:")
        print("   python deploy_contract.py")
        
    else:
        print("\nLa compilación falló")
        sys.exit(1)

if __name__ == "__main__":
    main()
