package com.gluconext.patientsdoctor.infrastructure.controller;

import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.gluconext.patientsdoctor.application.GetDoctorsUsecase;
import com.gluconext.patientsdoctor.domain.model.Patient;

@WebMvcTest(GetDoctorsController.class)
class GetDoctorsControllerTest {

	@Autowired
	private MockMvc mockMvc;

	@MockitoBean
	private GetDoctorsUsecase getDoctorsUsecase;

	@Test
	@DisplayName("GET /api/patient-doctor/doctors devuelve 200 y la lista de doctores del use case")
	void getDoctors_returns200AndDoctorList() throws Exception {
		// Arrange
		List<Patient> doctors = List.of(
			new Patient("123", "María", "López", "maria.lopez", "maria@test.com", List.of("doctor"))
		);
		when(getDoctorsUsecase.call()).thenReturn(doctors);

		// Act & Assert
		mockMvc.perform(get("/api/patient-doctor/doctors"))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$").isArray())
			.andExpect(jsonPath("$.length()").value(1))
			.andExpect(jsonPath("$[0].id").value("123"))
			.andExpect(jsonPath("$[0].name").value("María"))
			.andExpect(jsonPath("$[0].userName").value("maria.lopez"));

		verify(getDoctorsUsecase).call();
	}

	@Test
	@DisplayName("GET /api/patient-doctor/doctors con lista vacía devuelve 200 y array vacío")
	void getDoctors_whenEmpty_returns200AndEmptyArray() throws Exception {
		// Arrange
		when(getDoctorsUsecase.call()).thenReturn(List.of());

		// Act & Assert
		mockMvc.perform(get("/api/patient-doctor/doctors"))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$").isArray())
			.andExpect(jsonPath("$.length()").value(0));

		verify(getDoctorsUsecase).call();
	}
}
