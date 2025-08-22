from flask import Flask, request, jsonify
from web3 import Web3
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

RPC_URL = os.getenv("RPC_URL")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
ACCOUNT_ADDRESS = os.getenv("ACCOUNT_ADDRESS")

# Cargar ABI del contrato
with open("contract_abi.json", "r") as f:
    ABI = json.load(f)

w3 = Web3(Web3.HTTPProvider(RPC_URL))
try:
    _ = w3.eth.block_number
except Exception as e:
    raise Exception(f"No se pudo conectar a la red (eth_blockNumber falló): {e}")

# Normalizar dirección del contrato a checksum y validar
if not CONTRACT_ADDRESS:
    raise Exception("CONTRACT_ADDRESS no está definido en .env. Despliega el contrato o configura la dirección.")
try:
    CONTRACT_ADDRESS = Web3.to_checksum_address(CONTRACT_ADDRESS)
except Exception as e:
    raise Exception(f"Dirección de contrato inválida en .env: {CONTRACT_ADDRESS}. Usa una dirección checksum. Error: {e}")

# Normalizar la dirección de la cuenta emisora
try:
    ACCOUNT_ADDRESS = Web3.to_checksum_address(ACCOUNT_ADDRESS)
except Exception as e:
    raise Exception(f"Dirección de cuenta inválida en .env: {ACCOUNT_ADDRESS}. Usa una dirección checksum. Error: {e}")

contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)

@app.route("/get_data", methods=["GET"])
def get_data():
    try:
        # Intentar con el getter de la variable pública
        try:
            value = contract.functions.storedValue().call()
            return jsonify({"value": value})
        except Exception:
            # Fallback a la función explícita getValue()
            value = contract.functions.getValue().call()
            return jsonify({"value": value})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/set_data", methods=["POST"])
def set_data():
    try:
        data = request.json
        new_value = data.get("value")

        nonce = w3.eth.get_transaction_count(ACCOUNT_ADDRESS)
        # Estimar gas y construir la transacción (gasPrice 0 por defecto en redes Besu)
        estimated_gas = contract.functions.setValue(new_value).estimate_gas({
            "from": ACCOUNT_ADDRESS
        })
        gas_limit = int(estimated_gas * 1.2)
        tx = contract.functions.setValue(new_value).build_transaction({
            "from": ACCOUNT_ADDRESS,
            "nonce": nonce,
            "gas": gas_limit,
            "gasPrice": 0
        })

        signed_tx = w3.eth.account.sign_transaction(tx, private_key=PRIVATE_KEY)
        raw = getattr(signed_tx, 'raw_transaction', None) or getattr(signed_tx, 'rawTransaction')
        tx_hash = w3.eth.send_raw_transaction(raw)
        # Esperar confirmación para evitar lecturas antes de minado
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({
            "tx_hash": tx_hash.hex(),
            "status": receipt.status,
            "blockNumber": receipt.blockNumber
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/status", methods=["GET"])
def status():
    try:
        return jsonify({
            "rpc_url": RPC_URL,
            "contract_address": CONTRACT_ADDRESS,
            "account_address": ACCOUNT_ADDRESS,
            "current_block": w3.eth.block_number,
            "abi_functions": [item.get("name") for item in ABI if item.get("type") == "function"]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5057)
