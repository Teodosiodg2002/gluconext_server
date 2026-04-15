package com.gluconext.patientsdoctor.infrastructure.controller;

import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.gluconext.patientsdoctor.application.AssignPatientsToDoctorStudyUsecase;

@WebMvcTest(PostPatientDoctorController.class)
class PostPatientDoctorControllerTest {

	@Autowired
	private MockMvc mockMvc;

	@MockitoBean
	private AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase;

	@Test
	@DisplayName("POST /api/patients/{id}/doctors con body válido devuelve 200 y delega en el use case")
	void postPatientDoctor_withValidBody_returns200AndDelegates() throws Exception {
		// Arrange
		String body = """
			{
				"doctorId": "123",
				"studyId": "456",
				"studyName": "Study 1"
			}
			""";

		// Act & Assert
		mockMvc.perform(post("/api/patients/{patientId}/doctors", "101")
				.contentType(MediaType.APPLICATION_JSON)
				.content(body))
			.andExpect(status().isOk());

		verify(assignPatientsToDoctorStudyUseCase).assign(
			eq("123"),
			eq("456"),
			eq("Study 1"),
			eq(List.of("101"))
		);
	}

	@Test
	@DisplayName("POST /api/patients/{id}/doctors usa el id de path como único paciente")
	void postPatientDoctor_pathPatientIdIsPassedToUsecase() throws Exception {
		// Arrange
		String body = """
			{
				"doctorId": "doc-1",
				"studyId": "study-1",
				"studyName": "Other"
			}
			""";

		// Act & Assert
		mockMvc.perform(post("/api/patients/{patientId}/doctors", "202")
				.contentType(MediaType.APPLICATION_JSON)
				.content(body))
			.andExpect(status().isOk());

		verify(assignPatientsToDoctorStudyUseCase).assign(
			eq("doc-1"),
			eq("study-1"),
			eq("Other"),
			eq(List.of("202"))
		);
	}
}
