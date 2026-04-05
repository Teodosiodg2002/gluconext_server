package com.gluconext.patientsdoctor.infrastructure.controller;

import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;
import java.util.UUID;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.gluconext.patientsdoctor.application.GetDoctorPatientsUsecase;
import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.model.PatientWithStudy;
import com.gluconext.patientsdoctor.domain.model.Study;

@WebMvcTest(GetDoctorPatientsController.class)
class GetDoctorPatientsControllerTest {

	@Autowired
	private MockMvc mockMvc;

	@MockitoBean
	private GetDoctorPatientsUsecase getDoctorPatientsUsecase;

	@Test
	@DisplayName("GET /api/patient-doctor/doctors/{doctorId}/patients devuelve 200 y la lista de pacientes con estudio")
	void getDoctorPatients_returns200AndPatientWithStudyList() throws Exception {
		// Arrange
		String doctorId = "123";
		Patient patient = new Patient("1", "Juan", "García", "juan.garcia", "juan@test.com", List.of("participant"));
		Study study = new Study("456", "Study 1");
		UUID relationId = UUID.fromString("550e8400-e29b-41d4-a716-446655440099");
		List<PatientWithStudy> result = List.of(new PatientWithStudy(relationId, patient, study));
		when(getDoctorPatientsUsecase.call(eq(doctorId))).thenReturn(result);

		// Act & Assert
		mockMvc.perform(get("/api/patient-doctor/doctors/{doctorId}/patients", doctorId))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$").isArray())
			.andExpect(jsonPath("$.length()").value(1))
			.andExpect(jsonPath("$[0].id").value("550e8400-e29b-41d4-a716-446655440099"))
			.andExpect(jsonPath("$[0].patient.id").value("1"))
			.andExpect(jsonPath("$[0].patient.name").value("Juan"))
			.andExpect(jsonPath("$[0].study.id").value("456"))
			.andExpect(jsonPath("$[0].study.name").value("Study 1"));

		verify(getDoctorPatientsUsecase).call(doctorId);
	}

	@Test
	@DisplayName("GET /api/patient-doctor/doctors/{doctorId}/patients con lista vacía devuelve 200 y array vacío")
	void getDoctorPatients_whenEmpty_returns200AndEmptyArray() throws Exception {
		// Arrange
		String doctorId = "999";
		when(getDoctorPatientsUsecase.call(eq(doctorId))).thenReturn(List.of());

		// Act & Assert
		mockMvc.perform(get("/api/patient-doctor/doctors/{doctorId}/patients", doctorId))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$").isArray())
			.andExpect(jsonPath("$.length()").value(0));

		verify(getDoctorPatientsUsecase).call(doctorId);
	}
}
