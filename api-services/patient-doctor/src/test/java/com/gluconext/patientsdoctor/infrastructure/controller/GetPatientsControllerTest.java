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

import com.gluconext.patientsdoctor.application.GetPatientsUsecase;
import com.gluconext.patientsdoctor.domain.model.Patient;

@WebMvcTest(GetPatientsController.class)
class GetPatientsControllerTest {

	@Autowired
	private MockMvc mockMvc;

	@MockitoBean
	private GetPatientsUsecase getPatientsUsecase;

	@Test
	@DisplayName("GET /api/patient-doctor/patients devuelve 200 y la lista de pacientes del use case")
	void getPatients_returns200AndPatientList() throws Exception {
		// Arrange
		List<Patient> patients = List.of(
			new Patient("1", "Juan", "García", "juan.garcia", "juan@test.com", List.of("participant"))
		);
		when(getPatientsUsecase.call()).thenReturn(patients);

		// Act & Assert
		mockMvc.perform(get("/api/patient-doctor/patients"))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$").isArray())
			.andExpect(jsonPath("$.length()").value(1))
			.andExpect(jsonPath("$[0].id").value("1"))
			.andExpect(jsonPath("$[0].name").value("Juan"))
			.andExpect(jsonPath("$[0].userName").value("juan.garcia"));

		verify(getPatientsUsecase).call();
	}

	@Test
	@DisplayName("GET /api/patient-doctor/patients con lista vacía devuelve 200 y array vacío")
	void getPatients_whenEmpty_returns200AndEmptyArray() throws Exception {
		// Arrange
		when(getPatientsUsecase.call()).thenReturn(List.of());

		// Act & Assert
		mockMvc.perform(get("/api/patient-doctor/patients"))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$").isArray())
			.andExpect(jsonPath("$.length()").value(0));

		verify(getPatientsUsecase).call();
	}
}
