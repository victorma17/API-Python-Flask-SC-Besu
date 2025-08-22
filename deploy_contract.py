#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para desplegar el Smart Contract SimpleStorage en una red local de Besu
"""

import json
import os
from web3 import Web3
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def deploy_contract():
    """Despliega el contrato SimpleStorage en la red local de Besu"""
    
    # Configuración de conexión
    rpc_url = os.getenv('RPC_URL', 'http://localhost:8545')
    private_key = os.getenv('PRIVATE_KEY')
    account_address = os.getenv('ACCOUNT_ADDRESS')
    
    if not private_key or not account_address:
        print("Error: PRIVATE_KEY y ACCOUNT_ADDRESS deben estar definidos en .env")
        return None
    
    # Conectar a la red Besu
    try:
        w3 = Web3(Web3.HTTPProvider(rpc_url))
        # Algunos nodos Besu no habilitan WEB3_clientVersion; usar eth_blockNumber como check
        current_block = w3.eth.block_number
        print(f"Conectado a {rpc_url}")
        print(f"Numero de bloque actual: {current_block}")
    except Exception as e:
        print(f"Error de conexión: {e}")
        print("Sugerencia: inicia Besu con --rpc-http-api=ETH,NET,WEB3 o verifica que ETH esté habilitado")
        return None
    
    # Cargar el ABI del contrato
    try:
        with open('contract_abi.json', 'r') as f:
            contract_abi = json.load(f)
        print("ABI del contrato cargado")
    except FileNotFoundError:
        print("Error: No se encontró contract_abi.json")
        print("Compila primero el contrato SimpleStorage.sol")
        return None
    
    # Cargar el bytecode del contrato
    try:
        with open('contract_bytecode.json', 'r') as f:
            contract_bytecode = json.load(f)
        if isinstance(contract_bytecode, str) and not contract_bytecode.startswith('0x'):
            contract_bytecode = '0x' + contract_bytecode
        print("Bytecode del contrato cargado")
    except FileNotFoundError:
        print("Error: No se encontró contract_bytecode.json")
        print("Compila primero el contrato SimpleStorage.sol")
        return None
    
    # Crear instancia del contrato
    contract = w3.eth.contract(abi=contract_abi, bytecode=contract_bytecode)

    # Obtener el nonce, chainId y balance
    nonce = w3.eth.get_transaction_count(account_address)
    chain_id = w3.eth.chain_id
    try:
        balance_wei = w3.eth.get_balance(account_address)
        print(f"Balance de la cuenta: {balance_wei} wei")
    except Exception as e:
        print(f"No se pudo obtener el balance: {e}")

    # Valor inicial para el constructor (por ejemplo, 42)
    initial_value = 42

    # Estimar gas para el constructor (con fallback)
    gas_limit = 4500000
    try:
        estimated_gas = contract.constructor(initial_value).estimate_gas({
            'from': account_address
        })
        gas_limit = int(estimated_gas * 1.2)  # margen de seguridad 20%
        print(f"Gas estimado (constructor): {estimated_gas} -> límite usado: {gas_limit}")
    except Exception as e:
        print(f"Aviso: no se pudo estimar gas del constructor ({e}). Usando límite por defecto: {gas_limit}")

    # Construir la transacción de despliegue (legacy, gasPrice 0 típico en Besu/QBFT)
    transaction = contract.constructor(initial_value).build_transaction({
        'from': account_address,
        'nonce': nonce,
        'gas': gas_limit,
        'gasPrice': 0,
        'chainId': chain_id,
        'value': 0
    })
    
    # Firmar la transacción
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key)
    
    print(f"Desplegando contrato con valor inicial: {initial_value}")
    print(f"Gas a usar: {gas_limit}")
    print(f"Precio del gas: {transaction['gasPrice']} wei")
    
    try:
        # Enviar la transacción
        raw = getattr(signed_txn, 'raw_transaction', None) or getattr(signed_txn, 'rawTransaction')
        tx_hash = w3.eth.send_raw_transaction(raw)
        print(f"Transacción enviada: {tx_hash.hex()}")
        
        # Esperar a que se confirme
        print("Esperando confirmación...")
        tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if tx_receipt.status == 1:
            contract_address = tx_receipt.contractAddress
            print(f"Contrato desplegado exitosamente!")
            print(f"Dirección del contrato: {contract_address}")
            print(f"Hash de la transacción: {tx_hash.hex()}")
            print(f"Bloque: {tx_receipt.blockNumber}")
            print(f"Gas usado: {tx_receipt.gasUsed}")
            
            # Actualizar el archivo .env con la nueva dirección del contrato
            update_env_file(contract_address)
            
            return contract_address
        else:
            print("Error: La transacción falló")
            print(f"Hash: {tx_hash.hex()}  Bloque: {tx_receipt.blockNumber}  Gas usado: {tx_receipt.gasUsed}")
            # Intentar obtener traza de error si está habilitado el API DEBUG
            try:
                trace = w3.provider.make_request('debug_traceTransaction', [tx_hash.hex(), {}])
                print(f"debug_traceTransaction: {trace}")
            except Exception as te:
                print(f"No se pudo obtener debug_traceTransaction (habilita --rpc-http-api=DEBUG): {te}")
            return None
            
    except Exception as e:
        print(f"Error al desplegar: {e}")
        return None

def update_env_file(contract_address):
    """Actualiza el archivo .env con la nueva dirección del contrato"""
    env_file = '.env'
    
    if os.path.exists(env_file):
        # Leer el archivo actual
        with open(env_file, 'r') as f:
            lines = f.readlines()
        
        # Buscar y actualizar la línea CONTRACT_ADDRESS
        updated = False
        for i, line in enumerate(lines):
            if line.startswith('CONTRACT_ADDRESS='):
                lines[i] = f'CONTRACT_ADDRESS={contract_address}\n'
                updated = True
                break
        
        # Si no existe, añadirla
        if not updated:
            lines.append(f'CONTRACT_ADDRESS={contract_address}\n')
        
        # Escribir el archivo actualizado
        with open(env_file, 'w') as f:
            f.writelines(lines)
        
        print(f"Archivo .env actualizado con la nueva dirección del contrato")

def main():
    """Función principal"""
    print("Desplegando Smart Contract SimpleStorage en red local de Besu")
    print("=" * 60)
    
    contract_address = deploy_contract()
    
    if contract_address:
        print("\nDespliegue completado")
        print("Ahora puedes usar la API Flask para interactuar con el contrato")
        print(f"Dirección del contrato: {contract_address}")
    else:
        print("\nEl despliegue falló. Revisa los errores anteriores.")

if __name__ == "__main__":
    main()
