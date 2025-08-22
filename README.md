# API Flask para Besu: Lectura/Escritura de Smart Contracts

Este proyecto proporciona una API REST en Python/Flask para interactuar con un Smart Contract desplegado en una red privada de Hyperledger Besu (QBFT). Permite leer y escribir de forma sencilla contra el contrato sin exponer claves en el frontend.

Toda la configuración —como URL del RPC, dirección del contrato, ABI y clave privada— se define en variables de entorno. Incluye scripts para compilar el contrato Solidity y desplegarlo en la red local de Besu.


## Pre-requisitos

🟡 Python 3.10 o superior
🟡 pip instalado
🟡 solc instalado para compilar el contrato (opcional si ya tienes ABI/bytecode) en caso contrario ```$ brew install solidity```
🟡 Nodo Besu corriendo con API ETH/NET/WEB3 habilitada (puerto 8545 o el que esté habilitado en RPC de Besu, configurable en el .env)

---

## Parámetros de configuración

Los siguientes parámetros se gestionan vía `.env` y archivos de soporte:

- RPC_URL (por defecto: http://localhost:8545)
- CONTRACT_ADDRESS (dirección del contrato desplegado)
- PRIVATE_KEY (clave privada sin prefijo 0x)
- ACCOUNT_ADDRESS (dirección de la cuenta firmante)


Para configurar las variables de entorno copia el example y rellenalo con tus valores

```bash
cp env.example .env
```

## Instalación

Crea y activa un entorno virtual
```bash
python3.10 -m venv venv
source venv/bin/activate
```

Instala dependencias
```bash
pip install -r requirements.txt
```

## Compilación del contrato

Compila `SimpleStorage.sol` con y genera ABI/bytecode:
```bash
python3.10 compile_contract.py
```
Archivos generados:
- `contract_abi.json`
- `contract_bytecode.json`
- `contract_info.json`

## Despliegue del contrato

Despliega en tu Besu local (chainId detectado automáticamente, gasPrice 0):
```bash
python3.10 deploy_contract.py
```
Si el despliegue es exitoso, el script imprime la dirección y actualiza `CONTRACT_ADDRESS` en `.env`.

Nota: si tu nodo no permite estimación de gas o ciertas APIs, el script usa un límite de gas por defecto y mostrará información adicional para diagnóstico.


## Ejecución de la API

Inicia el servidor Flask (por defecto en puerto 5057):
```bash
python3.10 app.py
```
Endpoints:
- GET `/status` → configuración actual y bloque
- GET `/get_data` → lee el valor del contrato (`storedValue()` o `getValue()`)
- POST `/set_data` → escribe un nuevo valor con `setValue(uint256)`

Ejemplos:
```bash
curl http://localhost:5057/status
curl http://localhost:5057/get_data
curl -X POST http://localhost:5057/set_data -H "Content-Type: application/json" -d '{"value": 44}'
```

---

## Extra

Llamadas directas al RPC de Besu con curl:
```bash
curl -X POST http://localhost:8545 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'
```

Consola geth (opcional):
```bash
geth attach http://localhost:8545
```
Comandos útiles:
```
eth.chainId()
eth.blockNumber
web3.eth.getBalance("0x<cuenta>")
admin.peers
exit
```

---

## Solución de problemas

- Permisos de ejecución:
```bash
chmod +x app.py
```

- Dependencias desactualizadas:
```bash
pip install --upgrade pip
pip install --upgrade web3 flask
```

- No conecta al RPC:
Verifica que Besu esté levantado en 8545 con API ETH/NET/WEB3
Prueba `eth_blockNumber` con curl

- Dirección de contrato inválida o placeholder:
Asegúrate de que `CONTRACT_ADDRESS` en `.env` corresponde al contrato desplegado
Reinicia la API tras cambios en `.env`

- Incompatibilidad EVM / errores INVALID_OPERATION al desplegar:
Recompila con `compile_contract.py` (EVM Istanbul)
Parametriza Besu con `--rpc-http-api=ETH,NET,WEB3,DEBUG` para traza


