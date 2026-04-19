package com.gluconext.analytics_api_composer.domain.exception;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class AnalyticsUnavailableExceptionTest {

    @Test
    @DisplayName("construye excepción con mensaje que incluye el tipo de analytics")
    void constructsExceptionWithAnalyticsTypeInMessage() {
        // Arrange
        // Act
        AnalyticsUnavailableException ex = new AnalyticsUnavailableException("analytics", null);

        // Assert
        assertThat(ex.getMessage()).isEqualTo("Analytics of analytics is unavailable");
        assertThat(ex.getCause()).isNull();
    }

    @Test
    @DisplayName("construye excepción con causa encadenada")
    void constructsExceptionWithChainedCause() {
        // Arrange
        Throwable cause = new RuntimeException("Connection refused");

        // Act
        AnalyticsUnavailableException ex = new AnalyticsUnavailableException("analytics", cause);

        // Assert
        assertThat(ex.getMessage()).isEqualTo("Analytics of analytics is unavailable");
        assertThat(ex.getCause()).isSameAs(cause);
        assertThat(ex.getCause().getMessage()).isEqualTo("Connection refused");
    }
}
