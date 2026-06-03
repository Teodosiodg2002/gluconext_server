package com.gluconext.analytics_api_composer.integration;

import java.io.IOException;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import okhttp3.mockwebserver.MockWebServer;

public abstract class AbstractAnalyticsApiIntegrationTest {

	protected static MockWebServer meanProcessor;
	protected static MockWebServer trendProcessor;

	@BeforeAll
	static void startMockServers() throws IOException {
		meanProcessor = new MockWebServer();
		trendProcessor = new MockWebServer();
		meanProcessor.start();
		trendProcessor.start();
	}

	@AfterAll
	static void stopMockServers() throws IOException {
		if (meanProcessor != null) {
			meanProcessor.shutdown();
		}
		if (trendProcessor != null) {
			trendProcessor.shutdown();
		}
	}

	protected static String baseUrl(MockWebServer server) {
		return server.url("/").toString().replaceAll("/$", "");
	}

	@DynamicPropertySource
	static void processorEndpoints(DynamicPropertyRegistry registry) {
		registry.add("apianalytics.processors[0].datatype", () -> "glucose_mean");
		registry.add("apianalytics.processors[0].baseurl", () -> baseUrl(meanProcessor));
		registry.add("apianalytics.processors[0].datapath", () -> "/api/analytics-queries");
		registry.add("apianalytics.processors[1].datatype", () -> "glucose_trend");
		registry.add("apianalytics.processors[1].baseurl", () -> baseUrl(trendProcessor));
		registry.add("apianalytics.processors[1].datapath", () -> "/api/analytics-queries");
	}
}
