package com.gluconext.data_api_composer.infrastructure.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.context.annotation.Configuration;

import java.util.List;
import java.util.ArrayList;

@Configuration
@ConfigurationProperties(prefix = "apidata")
public class DataApiProperties {
    private List<ProcessorEntry> processors = new ArrayList<>();
    private int batchQueryConcurrency = 32;

    public List<ProcessorEntry> getProcessors() {
        return processors;
    }

    public void setProcessors(List<ProcessorEntry> processors) {
        this.processors = processors;
    }

    public int getBatchQueryConcurrency() {
        return batchQueryConcurrency;
    }

    public void setBatchQueryConcurrency(int batchQueryConcurrency) {
        this.batchQueryConcurrency = batchQueryConcurrency;
    }
}
