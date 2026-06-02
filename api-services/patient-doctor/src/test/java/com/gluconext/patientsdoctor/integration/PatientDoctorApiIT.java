package com.gluconext.patientsdoctor.integration;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.port.UserPort;
import com.gluconext.patientsdoctor.infrastructure.persistence.PatientJpaRepository;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("integration")
class PatientDoctorApiIT extends AbstractPostgresIntegrationTest {

	private static final String DOCTOR_ID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa";
	private static final String PATIENT_ID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb";
	private static final String STUDY_ID = "cccccccc-cccc-cccc-cccc-cccccccccccc";

	@Autowired
	private MockMvc mockMvc;

	@Autowired
	private PatientJpaRepository repository;

	@MockitoBean
	private UserPort userPort;

	@BeforeEach
	void cleanDatabase() {
		repository.deleteAll();
	}

	@Test
	@DisplayName("POST asigna en Postgres y GET /api/doctors/{id}/patients devuelve el paciente enriquecido")
	void postAssignment_thenGetDoctorPatients_returnsPersistedData() throws Exception {
		mockDoctorAndPatient();

		mockMvc.perform(post("/api/patients/{patientId}/doctors", PATIENT_ID)
						.contentType(MediaType.APPLICATION_JSON)
						.content("""
								{
								  "doctorId": "%s",
								  "studyId": "%s",
								  "studyName": "Estudio integración"
								}
								""".formatted(DOCTOR_ID, STUDY_ID)))
				.andExpect(status().isOk());

		assertThat(repository.findByDoctorId(DOCTOR_ID)).hasSize(1);

		mockMvc.perform(get("/api/doctors/{doctorId}/patients", DOCTOR_ID))
				.andExpect(status().isOk())
				.andExpect(jsonPath("$").isArray())
				.andExpect(jsonPath("$.length()").value(1))
				.andExpect(jsonPath("$[0].patient.id").value(PATIENT_ID))
				.andExpect(jsonPath("$[0].patient.name").value("Ana"))
				.andExpect(jsonPath("$[0].study.id").value(STUDY_ID))
				.andExpect(jsonPath("$[0].study.name").value("Estudio integración"))
				.andExpect(jsonPath("$[0].id").exists());
	}

	@Test
	@DisplayName("GET /api/doctors/{id}/patients sin filas en BD devuelve lista vacía")
	void getDoctorPatients_whenNoAssignments_returnsEmptyList() throws Exception {
		mockMvc.perform(get("/api/doctors/{doctorId}/patients", DOCTOR_ID))
				.andExpect(status().isOk())
				.andExpect(jsonPath("$").isArray())
				.andExpect(jsonPath("$.length()").value(0));
	}

	private void mockDoctorAndPatient() {
		when(userPort.findUserById(eq(DOCTOR_ID)))
				.thenReturn(new Patient(DOCTOR_ID, "Dr", "House", "dhouse", "d@test.com", List.of("doctor")));
		when(userPort.findUserById(eq(PATIENT_ID)))
				.thenReturn(new Patient(PATIENT_ID, "Ana", "García", "ana", "a@test.com", List.of("participant")));
	}
}
