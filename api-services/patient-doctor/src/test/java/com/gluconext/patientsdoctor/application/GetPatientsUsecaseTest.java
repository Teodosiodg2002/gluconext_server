package com.gluconext.patientsdoctor.application;

import static org.assertj.core.api.Assertions.assertThat;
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

import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.port.UserPort;

@ExtendWith(MockitoExtension.class)
class GetPatientsUsecaseTest {

	@Mock
	private UserPort userPort;

	private GetPatientsUsecase useCase;

	@BeforeEach
	void setUp() {
		useCase = new GetPatientsUsecase(userPort);
	}

	@Nested
	@DisplayName("call")
	class Call {

		@Test
		@DisplayName("cuando el port devuelve usuarios con rol participant, los filtra y devuelve")
		void whenPortReturnsUsersWithParticipantRole_thenFiltersAndReturns() {
			// Arrange
			Patient participant = new Patient("1", "Juan", "García", "juan", "juan@test.com", List.of("participant"));
			Patient doctor = new Patient("2", "María", "López", "maria", "maria@test.com", List.of("doctor"));
			when(userPort.findUsers()).thenReturn(List.of(participant, doctor));

			// Act
			List<Patient> result = useCase.call();

			// Assert
			assertThat(result).hasSize(1);
			assertThat(result.get(0)).isEqualTo(participant);
			verify(userPort).findUsers();
		}

		@Test
		@DisplayName("cuando el port devuelve lista vacía, retorna lista vacía")
		void whenPortReturnsEmpty_thenReturnsEmpty() {
			// Arrange
			when(userPort.findUsers()).thenReturn(List.of());

			// Act
			List<Patient> result = useCase.call();

			// Assert
			assertThat(result).isEmpty();
			verify(userPort).findUsers();
		}

		@Test
		@DisplayName("cuando el port devuelve solo doctores, retorna lista vacía")
		void whenPortReturnsOnlyDoctors_thenReturnsEmpty() {
			// Arrange
			Patient doctor = new Patient("1", "María", "López", "maria", "maria@test.com", List.of("doctor"));
			when(userPort.findUsers()).thenReturn(List.of(doctor));

			// Act
			List<Patient> result = useCase.call();

			// Assert
			assertThat(result).isEmpty();
			verify(userPort).findUsers();
		}
	}
}
