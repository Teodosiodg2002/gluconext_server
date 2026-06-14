package com.gluconext.patientmobileappbff.config;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import java.lang.reflect.Method;
import java.time.Instant;
import java.util.Collection;
import java.util.List;
import java.util.Map;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.core.env.Environment;
import org.springframework.security.authentication.AbstractAuthenticationToken;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.jwt.Jwt;

import reactor.core.publisher.Mono;

class SecurityConfigTest {

	private SecurityConfig securityConfig;

	@BeforeEach
	void setUp() {
		securityConfig = new SecurityConfig();
	}

	@Test
	@DisplayName("parseAllowedOriginPatterns usa fallback local cuando la propiedad es nula")
	void parseAllowedOriginPatterns_nullProperty_usesLocalFallback() throws Exception {
		Environment env = mock(Environment.class);
		when(env.getProperty("CORS_ALLOWED_ORIGIN_PATTERNS")).thenReturn(null);

		String[] patterns = invokeParseAllowedOriginPatterns(env);

		assertThat(patterns).containsExactly(
				"http://localhost:*",
				"http://127.0.0.1:*",
				"https://projects.ugr.es");
	}

	@Test
	@DisplayName("parseAllowedOriginPatterns usa fallback local cuando la propiedad está en blanco")
	void parseAllowedOriginPatterns_blankProperty_usesLocalFallback() throws Exception {
		Environment env = mock(Environment.class);
		when(env.getProperty("CORS_ALLOWED_ORIGIN_PATTERNS")).thenReturn("   ");

		String[] patterns = invokeParseAllowedOriginPatterns(env);

		assertThat(patterns).hasSize(3);
	}

	@Test
	@DisplayName("parseAllowedOriginPatterns recorta y filtra entradas vacías")
	void parseAllowedOriginPatterns_customValue_trimsAndFilters() throws Exception {
		Environment env = mock(Environment.class);
		when(env.getProperty("CORS_ALLOWED_ORIGIN_PATTERNS"))
				.thenReturn(" https://app.example.com , , https://other.example.com ");

		String[] patterns = invokeParseAllowedOriginPatterns(env);

		assertThat(patterns).containsExactly("https://app.example.com", "https://other.example.com");
	}

	@Test
	@DisplayName("parseAllowedOriginPatterns lanza excepción si no queda ningún patrón válido")
	void parseAllowedOriginPatterns_onlyEmptyEntries_throws() {
		Environment env = mock(Environment.class);
		when(env.getProperty("CORS_ALLOWED_ORIGIN_PATTERNS")).thenReturn(" , , ");

		assertThatThrownBy(() -> invokeParseAllowedOriginPatterns(env))
				.hasCauseInstanceOf(IllegalStateException.class)
				.hasRootCauseMessage("CORS_ALLOWED_ORIGIN_PATTERNS está vacío");
	}

	@Test
	@DisplayName("extractRealmRoles devuelve lista vacía si realm_access es nulo")
	void extractRealmRoles_nullRealmAccess_returnsEmpty() throws Exception {
		Jwt jwt = jwtBuilder().build();

		Collection<GrantedAuthority> authorities = invokeExtractRealmRoles(jwt);

		assertThat(authorities).isEmpty();
	}

	@Test
	@DisplayName("extractRealmRoles devuelve lista vacía si roles no es una lista")
	void extractRealmRoles_rolesNotList_returnsEmpty() throws Exception {
		Jwt jwt = jwtBuilder()
				.claim("realm_access", Map.of("roles", "participant"))
				.build();

		Collection<GrantedAuthority> authorities = invokeExtractRealmRoles(jwt);

		assertThat(authorities).isEmpty();
	}

	@Test
	@DisplayName("extractRealmRoles ignora roles que no son cadenas")
	void extractRealmRoles_mixedRoleTypes_filtersNonStrings() throws Exception {
		Jwt jwt = jwtBuilder()
				.claim("realm_access", Map.of("roles", List.of("participant", 99, "carp_admin")))
				.build();

		Collection<GrantedAuthority> authorities = invokeExtractRealmRoles(jwt);

		assertThat(authorities).containsExactly(
				new SimpleGrantedAuthority("ROLE_participant"),
				new SimpleGrantedAuthority("ROLE_carp_admin"));
	}

	@Test
	@DisplayName("keycloakJwtAuthenticationConverter mapea roles del JWT a authorities")
	void keycloakJwtAuthenticationConverter_mapsRealmRoles() throws Exception {
		Jwt jwt = jwtBuilder()
				.claim("realm_access", Map.of("roles", List.of("participant")))
				.build();

		AbstractAuthenticationToken token = invokeJwtConverter(jwt).block();

		assertThat(token).isNotNull();
		assertThat(token.getAuthorities())
				.containsExactly(new SimpleGrantedAuthority("ROLE_participant"));
	}

	private static Jwt.Builder jwtBuilder() {
		return Jwt.withTokenValue("test-token")
				.header("alg", "none")
				.issuedAt(Instant.now())
				.expiresAt(Instant.now().plusSeconds(3600))
				.subject("user-subject");
	}

	private static String[] invokeParseAllowedOriginPatterns(Environment env) throws Exception {
		Method method = SecurityConfig.class.getDeclaredMethod("parseAllowedOriginPatterns", Environment.class);
		method.setAccessible(true);
		return (String[]) method.invoke(null, env);
	}

	@SuppressWarnings("unchecked")
	private Collection<GrantedAuthority> invokeExtractRealmRoles(Jwt jwt) throws Exception {
		Method method = SecurityConfig.class.getDeclaredMethod("extractRealmRoles", Jwt.class);
		method.setAccessible(true);
		return (Collection<GrantedAuthority>) method.invoke(securityConfig, jwt);
	}

	@SuppressWarnings("unchecked")
	private Mono<AbstractAuthenticationToken> invokeJwtConverter(Jwt jwt) throws Exception {
		Method method = SecurityConfig.class.getDeclaredMethod("keycloakJwtAuthenticationConverter");
		method.setAccessible(true);
		var converter = (org.springframework.core.convert.converter.Converter<Jwt, Mono<AbstractAuthenticationToken>>)
				method.invoke(securityConfig);
		return converter.convert(jwt);
	}
}
