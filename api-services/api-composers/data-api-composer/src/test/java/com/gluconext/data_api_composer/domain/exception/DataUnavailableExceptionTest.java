package com.gluconext.data_api_composer.domain.exception;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class DataUnavailableExceptionTest {

    @Test
    @DisplayName("construye excepción con mensaje que incluye el tipo de dato")
    void constructsExceptionWithDataTypeInMessage() {
        // Arrange
        // Act
        DataUnavailableException ex = new DataUnavailableException("glucose", null);

        // Assert
        assertThat(ex.getMessage()).isEqualTo("Data of type glucose is unavailable");
        assertThat(ex.getCause()).isNull();
    }

    @Test
    @DisplayName("construye excepción con causa encadenada")
    void constructsExceptionWithChainedCause() {
        // Arrange
        Throwable cause = new RuntimeException("Connection refused");

        // Act
        DataUnavailableException ex = new DataUnavailableException("glucose", cause);

        // Assert
        assertThat(ex.getMessage()).isEqualTo("Data of type glucose is unavailable");
        assertThat(ex.getCause()).isSameAs(cause);
        assertThat(ex.getCause().getMessage()).isEqualTo("Connection refused");
    }
}
