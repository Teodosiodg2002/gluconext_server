package com.gluconext.patientgateway;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class PatientGatewayApplication {
	public static void main(String[] args) {
		System.out.println("Starting Patient Gateway Application...");
		SpringApplication.run(PatientGatewayApplication.class, args);
	}

}
