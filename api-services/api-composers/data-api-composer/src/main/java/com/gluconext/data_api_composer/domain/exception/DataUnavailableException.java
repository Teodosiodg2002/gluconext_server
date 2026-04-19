package com.gluconext.data_api_composer.domain.exception;

public class DataUnavailableException extends RuntimeException {
    public DataUnavailableException(String dataType, Throwable cause) {
        super("Data of type " + dataType + " is unavailable", cause);
    }
}
