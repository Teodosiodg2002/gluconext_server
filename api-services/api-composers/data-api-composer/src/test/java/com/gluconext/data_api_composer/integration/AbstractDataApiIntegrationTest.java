package com.gluconext.data_api_composer.integration;

import java.io.IOException;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import okhttp3.mockwebserver.MockWebServer;

public abstract class AbstractDataApiIntegrationTest {

	protected static MockWebServer glucoseProcessor;
	protected static MockWebServer stepProcessor;

	@BeforeAll
	static void startMockServers() throws IOException {
		glucoseProcessor = new MockWebServer();
		stepProcessor = new MockWebServer();
		glucoseProcessor.start();
		stepProcessor.start();
	}

	@AfterAll
	static void stopMockServers() throws IOException {
		if (glucoseProcessor != null) {
			glucoseProcessor.shutdown();
		}
		if (stepProcessor != null) {
			stepProcessor.shutdown();
		}
	}

	protected static String baseUrl(MockWebServer server) {
		return server.url("/").toString().replaceAll("/$", "");
	}

	@DynamicPropertySource
	static void processorEndpoints(DynamicPropertyRegistry registry) {
		registry.add("apidata.processors[0].datatype", () -> "glucose");
		registry.add("apidata.processors[0].baseurl", () -> baseUrl(glucoseProcessor));
		registry.add("apidata.processors[0].datapath", () -> "/api/data");
		registry.add("apidata.processors[1].datatype", () -> "step");
		registry.add("apidata.processors[1].baseurl", () -> baseUrl(stepProcessor));
		registry.add("apidata.processors[1].datapath", () -> "/api/data");
	}
}
