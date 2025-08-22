// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title SimpleStorage
 * @dev Un contrato simple para almacenar y recuperar un valor
 * @author Tu Nombre
 */
contract SimpleStorage {
    // Variable pública para almacenar el valor
    uint256 public storedValue;
    
    // Evento emitido cuando se actualiza el valor
    event ValueUpdated(uint256 newValue, address indexed sender);
    
    /**
     * @dev Constructor del contrato
     * @param initialValue Valor inicial para almacenar
     */
    constructor(uint256 initialValue) {
        storedValue = initialValue;
        emit ValueUpdated(initialValue, msg.sender);
    }
    
    /**
     * @dev Función para actualizar el valor almacenado
     * @param newValue Nuevo valor a almacenar
     */
    function setValue(uint256 newValue) public {
        storedValue = newValue;
        emit ValueUpdated(newValue, msg.sender);
    }
    
    /**
     * @dev Función para obtener el valor actual
     * @return El valor almacenado
     */
    function getValue() public view returns (uint256) {
        return storedValue;
    }
    
    /**
     * @dev Función para incrementar el valor en 1
     */
    function incrementValue() public {
        storedValue++;
        emit ValueUpdated(storedValue, msg.sender);
    }
    
    /**
     * @dev Función para decrementar el valor en 1
     */
    function decrementValue() public {
        require(storedValue > 0, "Value cannot be negative");
        storedValue--;
        emit ValueUpdated(storedValue, msg.sender);
    }
}
