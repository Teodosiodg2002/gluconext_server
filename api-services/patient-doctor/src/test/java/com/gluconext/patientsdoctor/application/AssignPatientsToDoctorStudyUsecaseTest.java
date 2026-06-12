package com.gluconext.patientsdoctor.application;

import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

import com.gluconext.patientsdoctor.domain.exception.InvalidKeycloakUserIdException;
import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.port.UserPort;

@ExtendWith(MockitoExtension.class)
class AssignPatientsToDoctorStudyUsecaseTest {

	private static final String DOCTOR_UUID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa";
	private static final String PATIENT_UUID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb";

	@Mock
	private CreatePatientDoctorUsecase createPatientDoctorUsecase;

	@Mock
	private UserPort userPort;

	private AssignPatientsToDoctorStudyUsecase useCase;

	@BeforeEach
	void setUp() {
		useCase = new AssignPatientsToDoctorStudyUsecase(createPatientDoctorUsecase, userPort);
	}

	@Nested
	@DisplayName("assign")
	class Assign {

		@Test
		@DisplayName("cuando doctor y paciente son UUID válidos y existen en Keycloak, crea la relación")
		void whenValidUuids_thenCreates() {
			// Arrange
			Patient doctor = new Patient(DOCTOR_UUID, "a", "b", "doc", "d@test.com", List.of("doctor"));
			Patient patient = new Patient(PATIENT_UUID, "p", "q", "u", "p@test.com", List.of());
			when(userPort.findUserById(DOCTOR_UUID)).thenReturn(doctor);
			when(userPort.findUserById(PATIENT_UUID)).thenReturn(patient);

			// Act
			useCase.assign(DOCTOR_UUID, "study-1", "Study A", List.of(PATIENT_UUID));

			// Assert
			verify(createPatientDoctorUsecase).createPatientDoctor(PATIENT_UUID, DOCTOR_UUID, "study-1", "Study A");
		}

		@Test
		@DisplayName("cuando patientIds es null, no hace nada")
		void whenPatientIdsNull_thenDoesNothing() {
			// Act
			useCase.assign(DOCTOR_UUID, "456", "Study 1", null);

			// Assert
			verify(userPort, never()).findUserById(any());
			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}

		@Test
		@DisplayName("cuando patientIds está vacío, no hace nada")
		void whenPatientIdsEmpty_thenDoesNothing() {
			// Act
			useCase.assign(DOCTOR_UUID, "456", "Study 1", List.of());

			// Assert
			verify(userPort, never()).findUserById(any());
			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}

		@Test
		@DisplayName("doctorId con formato inválido → excepción de dominio")
		void whenDoctorIdNotUuid_thenInvalidKeycloakUserId() {
			// Act & Assert
			assertThrows(InvalidKeycloakUserIdException.class,
					() -> useCase.assign("not-uuid", "s", "n", List.of(PATIENT_UUID)));

			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}

		@Test
		@DisplayName("patientId con formato inválido → excepción de dominio")
		void whenPatientIdNotUuid_thenInvalidKeycloakUserId() {
			// Arrange
			Patient doctor = new Patient(DOCTOR_UUID, "a", "b", "d", "d@test.com", List.of("doctor"));
			when(userPort.findUserById(DOCTOR_UUID)).thenReturn(doctor);

			// Act & Assert
			assertThrows(InvalidKeycloakUserIdException.class,
					() -> useCase.assign(DOCTOR_UUID, "s", "n", List.of("correo@test.com")));

			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}

		@Test
		@DisplayName("doctor no existe en Keycloak → 404")
		void whenDoctorMissing_thenNotFound() {
			// Arrange
			when(userPort.findUserById(DOCTOR_UUID)).thenReturn(null);

			// Act & Assert
			ResponseStatusException ex = assertThrows(ResponseStatusException.class,
					() -> useCase.assign(DOCTOR_UUID, "s", "n", List.of(PATIENT_UUID)));

			// Assert
			assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND);
			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}

		@Test
		@DisplayName("usuario doctorId sin rol doctor → 400")
		void whenNotDoctorRole_thenBadRequest() {
			// Arrange
			Patient notDoctor = new Patient(DOCTOR_UUID, "a", "b", "u", "u@test.com", List.of("participant"));
			when(userPort.findUserById(DOCTOR_UUID)).thenReturn(notDoctor);

			// Act & Assert
			ResponseStatusException ex = assertThrows(ResponseStatusException.class,
					() -> useCase.assign(DOCTOR_UUID, "s", "n", List.of(PATIENT_UUID)));

			// Assert
			assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.BAD_REQUEST);
			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}

		@Test
		@DisplayName("paciente no existe → 404")
		void whenPatientMissing_thenNotFound() {
			// Arrange
			Patient doctor = new Patient(DOCTOR_UUID, "a", "b", "d", "d@test.com", List.of("doctor"));
			when(userPort.findUserById(DOCTOR_UUID)).thenReturn(doctor);
			when(userPort.findUserById(PATIENT_UUID)).thenReturn(null);

			// Act & Assert
			ResponseStatusException ex = assertThrows(ResponseStatusException.class,
					() -> useCase.assign(DOCTOR_UUID, "s", "n", List.of(PATIENT_UUID)));

			// Assert
			assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND);
			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}
	}
}
