package com.gluconext.patientmobileappbff.support;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.security.oauth2.jwt.ReactiveJwtDecoder;

import reactor.core.publisher.Mono;

@Configuration
@Profile({"test", "integration"})
public class TestJwtDecoderConfig {

	@Bean
	ReactiveJwtDecoder reactiveJwtDecoder() {
		return token -> Mono.just(ReactiveJwtTestSupport.jwtWithRoles(
				"bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
				java.util.List.of("participant")));
	}
}
