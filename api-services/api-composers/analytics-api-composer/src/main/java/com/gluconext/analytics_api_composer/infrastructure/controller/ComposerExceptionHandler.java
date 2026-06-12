package com.gluconext.analytics_api_composer.infrastructure.controller;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;

@RestControllerAdvice
public class ComposerExceptionHandler {

    @ExceptionHandler(AnalyticsUnavailableException.class)
    public ResponseEntity<Void> handleAnalyticsUnavailable(AnalyticsUnavailableException exception) {
        return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).build();
    }
}
