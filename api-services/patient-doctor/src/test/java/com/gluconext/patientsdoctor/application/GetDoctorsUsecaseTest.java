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
class GetDoctorsUsecaseTest {

	@Mock
	private UserPort userPort;

	private GetDoctorsUsecase useCase;

	@BeforeEach
	void setUp() {
		useCase = new GetDoctorsUsecase(userPort);
	}

	@Nested
	@DisplayName("call")
	class Call {

		@Test
		@DisplayName("cuando el port devuelve usuarios con rol doctor, los filtra y devuelve")
		void whenPortReturnsUsersWithDoctorRole_thenFiltersAndReturns() {
			// Arrange
			Patient doctor = new Patient("1", "María", "López", "maria", "maria@test.com", List.of("doctor"));
			Patient participant = new Patient("2", "Juan", "García", "juan", "juan@test.com", List.of("participant"));
			when(userPort.findUsers()).thenReturn(List.of(doctor, participant));

			// Act
			List<Patient> result = useCase.call();

			// Assert
			assertThat(result).hasSize(1);
			assertThat(result.get(0)).isEqualTo(doctor);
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
		@DisplayName("cuando el port devuelve solo participantes, retorna lista vacía")
		void whenPortReturnsOnlyParticipants_thenReturnsEmpty() {
			// Arrange
			Patient participant = new Patient("1", "Juan", "García", "juan", "juan@test.com", List.of("participant"));
			when(userPort.findUsers()).thenReturn(List.of(participant));

			// Act
			List<Patient> result = useCase.call();

			// Assert
			assertThat(result).isEmpty();
			verify(userPort).findUsers();
		}
	}
}
