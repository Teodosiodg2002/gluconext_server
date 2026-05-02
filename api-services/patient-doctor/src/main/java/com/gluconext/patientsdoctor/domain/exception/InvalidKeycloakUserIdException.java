package com.gluconext.patientsdoctor.domain.exception;

/**
 * El identificador no es un UUID de usuario de Keycloak válido.
 */
public class InvalidKeycloakUserIdException extends IllegalArgumentException {

    public InvalidKeycloakUserIdException(String message) {
        super(message);
    }

    public InvalidKeycloakUserIdException(String message, Throwable cause) {
        super(message, cause);
    }
}
