package com.gluconext.analytics_api_composer.infrastructure.config;

import java.util.ArrayList;
import java.util.List;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@ConfigurationProperties(prefix = "apianalytics")
public class AnalyticsApiProperties {
    private List<ProcessorEntry> processors = new ArrayList<>();

    public List<ProcessorEntry> getProcessors() {
        return processors;
    }

    public void setProcessors(List<ProcessorEntry> processors) {
        this.processors = processors;
    }
}

