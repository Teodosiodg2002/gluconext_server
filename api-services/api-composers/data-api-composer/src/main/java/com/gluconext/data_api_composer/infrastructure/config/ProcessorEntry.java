package com.gluconext.data_api_composer.infrastructure.config;

public class ProcessorEntry {
    private String baseUrl;
    private String dataPath;
    private String dataBatchPath;
    private String dataType;

    public String getBaseUrl() {
        return baseUrl;
    }

    public void setBaseUrl(String baseUrl) {
        this.baseUrl = baseUrl;
    }

    public String getDataPath() {
        return dataPath;
    }

    public void setDataPath(String dataPath) {
        this.dataPath = dataPath;
    }

    public String getDataBatchPath() {
        if (dataBatchPath != null && !dataBatchPath.isBlank()) {
            return dataBatchPath;
        }
        return dataPath + "/batch";
    }

    public void setDataBatchPath(String dataBatchPath) {
        this.dataBatchPath = dataBatchPath;
    }

    public String getDataType() {
        return dataType;
    }

    public void setDataType(String dataType) {
        this.dataType = dataType;
    }
}
