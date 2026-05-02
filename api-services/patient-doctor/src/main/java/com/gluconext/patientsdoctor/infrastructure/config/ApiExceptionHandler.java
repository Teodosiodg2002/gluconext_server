package com.gluconext.patientsdoctor.infrastructure.config;

import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import com.gluconext.patientsdoctor.domain.exception.InvalidKeycloakUserIdException;

@RestControllerAdvice
public class ApiExceptionHandler {

    @ExceptionHandler(InvalidKeycloakUserIdException.class)
    public ProblemDetail handleInvalidKeycloakUserId(InvalidKeycloakUserIdException ex) {
        ProblemDetail detail = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, ex.getMessage());
        detail.setTitle("Identificador de usuario inválido");
        return detail;
    }
}
