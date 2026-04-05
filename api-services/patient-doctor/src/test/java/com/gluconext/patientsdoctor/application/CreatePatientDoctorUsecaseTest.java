package com.gluconext.patientsdoctor.application;

import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.verify;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import com.gluconext.patientsdoctor.domain.port.PatientsDoctorPort;

@ExtendWith(MockitoExtension.class)
class CreatePatientDoctorUsecaseTest {

	@Mock
	private PatientsDoctorPort port;

	private CreatePatientDoctorUsecase useCase;

	@BeforeEach
	void setUp() {
		useCase = new CreatePatientDoctorUsecase(port);
	}

	@Nested
	@DisplayName("createPatientDoctor")
	class CreatePatientDoctor {

		@Test
		@DisplayName("delega en el port con PatientDoctor correcto")
		void delegatesToPortWithCorrectPatientDoctor() {
			// Arrange
			String patientId = "1";
			String doctorId = "123";
			String studyId = "456";
			String studyName = "Study 1";
			
			// Act
			useCase.createPatientDoctor(patientId, doctorId, studyId, studyName);

			// Assert
			verify(port).create(argThat(pd ->
				pd.id() == null
					&& patientId.equals(pd.patientId())
					&& doctorId.equals(pd.doctorId())
					&& studyId.equals(pd.studyId())
					&& studyName.equals(pd.studyName())
			));
		}
	}
}
