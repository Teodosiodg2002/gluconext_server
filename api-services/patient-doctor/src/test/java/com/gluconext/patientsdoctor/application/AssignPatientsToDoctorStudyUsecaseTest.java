package com.gluconext.patientsdoctor.application;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Arrays;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import com.gluconext.patientsdoctor.domain.port.UserPort;

@ExtendWith(MockitoExtension.class)
class AssignPatientsToDoctorStudyUsecaseTest {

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
		@DisplayName("cuando hay usernames válidos, resuelve a IDs y crea patient-doctor para cada uno")
		void whenValidUsernames_thenResolvesAndCreates() {
			// Arrange
			String doctorId = "123";
			String studyId = "456";
			String studyName = "Study 1";
			List<String> usernames = List.of("101", "102");
			when(userPort.resolveToUserIds(eq(usernames))).thenReturn(List.of("1", "2"));

			// Act
			useCase.assign(doctorId, studyId, studyName, usernames);

			// Assert
			verify(userPort).resolveToUserIds(usernames);
			verify(createPatientDoctorUsecase).createPatientDoctor("1", doctorId, studyId, "Study 1");
			verify(createPatientDoctorUsecase).createPatientDoctor("2", doctorId, studyId, "Study 1");
		}

		@Test
		@DisplayName("cuando patientIds es null, no hace nada")
		void whenPatientIdsNull_thenDoesNothing() {
			// Act
			useCase.assign("123", "456", "Study 1", null);

			// Assert
			verify(userPort, never()).resolveToUserIds(any());
			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}

		@Test
		@DisplayName("cuando patientIds está vacío, no hace nada")
		void whenPatientIdsEmpty_thenDoesNothing() {
			// Act
			useCase.assign("123", "456", "Study 1", List.of());

			// Assert
			verify(userPort, never()).resolveToUserIds(any());
			verify(createPatientDoctorUsecase, never()).createPatientDoctor(any(), any(), any(), any());
		}

		@Test
		@DisplayName("cuando resolveToUserIds devuelve nulls, no crea para esos")
		void whenResolveReturnsNulls_thenSkipsThose() {
			// Arrange
			String doctorId = "123";
			String studyId = "456";
			String studyName = "Study 1";
			List<String> usernames = List.of("301", "302");
			when(userPort.resolveToUserIds(eq(usernames))).thenReturn(Arrays.asList(null, "2"));

			// Act
			useCase.assign(doctorId, studyId, studyName, usernames);

			// Assert
			verify(createPatientDoctorUsecase).createPatientDoctor("2", doctorId, studyId, "Study 1");
			verify(createPatientDoctorUsecase, times(1)).createPatientDoctor(any(), any(), any(), any());
		}
	}
}
