package com.gluconext.doctorwebappbff.support;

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
				"aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
				java.util.List.of("doctor")));
	}
}
