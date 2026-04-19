package com.gluconext.analytics_api_composer.domain.exception;

public class AnalyticsUnavailableException extends RuntimeException {
    public AnalyticsUnavailableException(String analyticsType, Throwable cause) {
        super("Analytics of " + analyticsType + " is unavailable", cause);
    }
}
