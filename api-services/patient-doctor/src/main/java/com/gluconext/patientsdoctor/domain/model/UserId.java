package com.gluconext.patientsdoctor.domain.model;

import java.util.UUID;

import com.gluconext.patientsdoctor.domain.exception.InvalidKeycloakUserIdException;

public record UserId(String value) {

    public UserId {
        if (value == null || value.isBlank()) {
            throw new InvalidKeycloakUserIdException("El id de usuario no puede estar vacío");
        }
        try {
            value = UUID.fromString(value.trim()).toString();
        } catch (IllegalArgumentException e) {
            throw new InvalidKeycloakUserIdException("El id de usuario debe ser un UUID válido", e);
        }
    }

    public static UserId of(String raw) {
        return new UserId(raw);
    }
}
