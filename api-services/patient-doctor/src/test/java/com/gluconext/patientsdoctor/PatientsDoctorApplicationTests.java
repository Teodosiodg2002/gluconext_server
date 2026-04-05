package com.gluconext.patientsdoctor;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

import com.gluconext.patientsdoctor.infrastructure.persistence.PatientJpaRepository;

@SpringBootTest(
		classes = PatientsDoctorApplication.class,
		properties = {
				"spring.autoconfigure.exclude="
						+ "org.springframework.boot.jdbc.autoconfigure.DataSourceAutoConfiguration,"
						+ "org.springframework.boot.hibernate.autoconfigure.HibernateJpaAutoConfiguration,"
						+ "org.springframework.boot.data.jpa.autoconfigure.DataJpaRepositoriesAutoConfiguration",
				"keycloak.realm=Carp"
		})
class PatientsDoctorApplicationTests {

	@MockitoBean
	private PatientJpaRepository patientJpaRepository;

	@Test
	void contextLoads() {
	}

}
