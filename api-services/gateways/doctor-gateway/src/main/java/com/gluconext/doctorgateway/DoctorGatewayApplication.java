package com.gluconext.doctorgateway;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class DoctorGatewayApplication {

	public static void main(String[] args) {
		System.out.println("Starting Doctor Gateway Application...");
		SpringApplication.run(DoctorGatewayApplication.class, args);
	}

}
