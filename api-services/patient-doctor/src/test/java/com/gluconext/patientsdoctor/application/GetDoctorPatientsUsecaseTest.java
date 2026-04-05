package com.gluconext.patientsdoctor.application;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.List;
import java.util.UUID;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.model.PatientDoctor;
import com.gluconext.patientsdoctor.domain.model.PatientWithStudy;
import com.gluconext.patientsdoctor.domain.model.Study;
import com.gluconext.patientsdoctor.domain.port.PatientsDoctorPort;
import com.gluconext.patientsdoctor.domain.port.UserPort;

@ExtendWith(MockitoExtension.class)
class GetDoctorPatientsUsecaseTest {

	@Mock
	private UserPort userPort;

	@Mock
	private PatientsDoctorPort patientsDoctorPort;

	private GetDoctorPatientsUsecase useCase;

	@BeforeEach
	void setUp() {
		useCase = new GetDoctorPatientsUsecase(userPort, patientsDoctorPort);
	}

	@Nested
	@DisplayName("call")
	class Call {

		@Test
		@DisplayName("cuando el port devuelve patientDoctors y el userPort encuentra pacientes, devuelve PatientWithStudy")
		void whenPortReturnsPatientDoctors_andUserFound_thenReturnsPatientWithStudy() {
			// Arrange
			String doctorId = "123";
			UUID relationId = UUID.fromString("11111111-1111-1111-1111-111111111111");
			PatientDoctor pd1 = new PatientDoctor(relationId, "1", doctorId, "100", "Study 1", null, null);
			Patient patient = new Patient("1", "Juan", "García", "juan", "juan@test.com", List.of("participant"));
			Study study = new Study("100", "Study 1");
			when(patientsDoctorPort.findByDoctorId(eq(doctorId))).thenReturn(List.of(pd1));
			when(userPort.findUserById(eq("1"))).thenReturn(patient);

			// Act
			List<PatientWithStudy> result = useCase.call(doctorId);

			// Assert
			assertThat(result).hasSize(1);
			assertThat(result.get(0).id()).isEqualTo(relationId);
			assertThat(result.get(0).patient()).isEqualTo(patient);
			assertThat(result.get(0).study()).isEqualTo(study);
			verify(patientsDoctorPort).findByDoctorId(doctorId);
			verify(userPort).findUserById("1");
		}

		@Test
		@DisplayName("cuando el userPort devuelve null para un paciente, no lo incluye en el resultado")
		void whenUserPortReturnsNull_thenExcludesFromResult() {
			// Arrange
			String doctorId = "123";
			PatientDoctor pd1 = new PatientDoctor(
					UUID.fromString("22222222-2222-2222-2222-222222222222"),
					"1",
					doctorId,
					"100",
					"Study 1",
					null,
					null);
			when(patientsDoctorPort.findByDoctorId(eq(doctorId))).thenReturn(List.of(pd1));
			when(userPort.findUserById(eq("1"))).thenReturn(null);

			// Act
			List<PatientWithStudy> result = useCase.call(doctorId);

			// Assert
			assertThat(result).isEmpty();
			verify(userPort).findUserById("1");
		}

		@Test
		@DisplayName("cuando no hay patientDoctors para el doctor, retorna lista vacía")
		void whenNoPatientDoctors_thenReturnsEmpty() {
			// Arrange
			String doctorId = "999";
			when(patientsDoctorPort.findByDoctorId(eq(doctorId))).thenReturn(List.of());

			// Act
			List<PatientWithStudy> result = useCase.call(doctorId);

			// Assert
			assertThat(result).isEmpty();
			verify(patientsDoctorPort).findByDoctorId(doctorId);
			verify(userPort, never()).findUserById(any());
		}
	}
}
