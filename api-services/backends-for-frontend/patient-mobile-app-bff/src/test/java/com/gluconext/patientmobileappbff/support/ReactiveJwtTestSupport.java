package com.gluconext.patientmobileappbff.support;

import static org.springframework.security.test.web.reactive.server.SecurityMockServerConfigurers.mockJwt;

import java.time.Instant;
import java.util.List;
import java.util.Map;

import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.test.web.reactive.server.WebTestClientConfigurer;

public final class ReactiveJwtTestSupport {

	private ReactiveJwtTestSupport() {
	}

	public static Jwt jwtWithRoles(String subject, List<String> roles) {
		return Jwt.withTokenValue("integration-test-token")
				.header("alg", "none")
				.issuedAt(Instant.now())
				.expiresAt(Instant.now().plusSeconds(3600))
				.subject(subject)
				.claim("realm_access", Map.of("roles", roles))
				.build();
	}

	/** mockJwt no usa el JwtAuthenticationConverter de Keycloak; hay que fijar ROLE_* explícitamente. */
	public static WebTestClientConfigurer authenticatedAs(String subject, String... roles) {
		GrantedAuthority[] authorities = java.util.Arrays.stream(roles)
				.map(role -> new SimpleGrantedAuthority("ROLE_" + role))
				.toArray(GrantedAuthority[]::new);
		return mockJwt()
				.jwt(jwtWithRoles(subject, List.of(roles)))
				.authorities(authorities);
	}
}
