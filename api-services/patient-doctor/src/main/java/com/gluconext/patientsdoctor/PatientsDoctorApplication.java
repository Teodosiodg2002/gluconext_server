package com.gluconext.patientsdoctor;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.data.jpa.repository.config.EnableJpaAuditing;

@SpringBootApplication
@EnableJpaAuditing
public class PatientsDoctorApplication {

	public static void main(String[] args) {
		SpringApplication.run(PatientsDoctorApplication.class, args);
	}

}
