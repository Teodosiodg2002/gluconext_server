package com.gluconext.analytics_api_composer.infrastructure.config;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.tuple;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

// TFM (US #7, tarea #12): comprueba las Analytics que el Composer conoce al arrancar.
@SpringBootTest
class RegisteredAnalyticsTest {

    @Autowired
    private AnalyticsApiProperties properties;

    @Test
    @DisplayName("conoce las tres Analytics de antes y la que predice con el modelo de cada paciente")
    void knowsTheFourAnalytics() {
        assertThat(properties.getProcessors())
                .extracting(ProcessorEntry::getDataType, ProcessorEntry::getBaseUrl, ProcessorEntry::getDataPath)
                .containsExactly(
                        tuple("glucose_mean", "http://glucose-mean-analytics:6010", "/api/analytics-queries"),
                        tuple("glucose_weight_linear", "http://glucose-weight-linear-analytics:6010",
                                "/api/analytics-queries"),
                        tuple("glucose_trend", "http://glucose-trend-analytics:6010", "/api/analytics-queries"),
                        tuple("glucose_model", "http://glucose-model-analytics:6010", "/api/analytics-queries"));
    }
}
