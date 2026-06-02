package com.gluconext.patientsdoctor;

import static org.mockito.Answers.RETURNS_DEEP_STUBS;
import static org.mockito.Mockito.withSettings;

import org.keycloak.admin.client.Keycloak;
import org.mockito.Mockito;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;

@Configuration
@Profile({"test", "integration"})
public class KeycloakMockConfiguration {

	@Bean
	public Keycloak keycloakAdminClient() {
		return Mockito.mock(Keycloak.class, withSettings().defaultAnswer(RETURNS_DEEP_STUBS));
	}
}
