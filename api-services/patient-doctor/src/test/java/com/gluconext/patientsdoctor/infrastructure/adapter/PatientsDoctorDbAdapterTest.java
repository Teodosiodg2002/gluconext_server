package com.gluconext.patientsdoctor.infrastructure.adapter;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.argThat;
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

import com.gluconext.patientsdoctor.domain.model.PatientDoctor;
import com.gluconext.patientsdoctor.infrastructure.persistence.PatientJpaRepository;
import com.gluconext.patientsdoctor.infrastructure.persistence.entity.PatientDoctorEntity;

@ExtendWith(MockitoExtension.class)
class PatientsDoctorDbAdapterTest {

	@Mock
	private PatientJpaRepository repository;

	private PatientsDoctorDbAdapter adapter;

	@BeforeEach
	void setUp() {
		adapter = new PatientsDoctorDbAdapter(repository);
	}

	@Nested
	@DisplayName("findByDoctorId")
	class FindByDoctorId {

		@Test
		@DisplayName("cuando el repository devuelve entidades, mapea correctamente a PatientDoctor")
		void whenRepositoryReturnsEntities_thenMapsToPatientDoctor() {
			// Arrange
			String doctorId = "123";
			PatientDoctorEntity entity1 = createEntity("1", doctorId, "100", "Study 1");
			PatientDoctorEntity entity2 = createEntity("2", doctorId, "200", "Study 2");
			when(repository.findByDoctorId(doctorId)).thenReturn(List.of(entity1, entity2));

			// Act
			List<PatientDoctor> result = adapter.findByDoctorId(doctorId);

			// Assert
			assertThat(result).hasSize(2);
			assertThat(result.get(0).id()).isEqualTo(entity1.getId());
			assertThat(result.get(0)).extracting(
				PatientDoctor::patientId,
				PatientDoctor::doctorId,
				PatientDoctor::studyId,
				PatientDoctor::studyName
			).containsExactly("1", doctorId, "100", "Study 1");
			assertThat(result.get(1).id()).isEqualTo(entity2.getId());
			assertThat(result.get(1)).extracting(
				PatientDoctor::patientId,
				PatientDoctor::doctorId,
				PatientDoctor::studyId,
				PatientDoctor::studyName
			).containsExactly("2", doctorId, "200", "Study 2");
			verify(repository).findByDoctorId(doctorId);
		}

		@Test
		@DisplayName("cuando el repository devuelve lista vacía, retorna lista vacía")
		void whenRepositoryReturnsEmpty_thenReturnsEmpty() {
			// Arrange
			String doctorId = "999";
			when(repository.findByDoctorId(doctorId)).thenReturn(List.of());

			// Act
			List<PatientDoctor> result = adapter.findByDoctorId(doctorId);

			// Assert
			assertThat(result).isEmpty();
			verify(repository).findByDoctorId(doctorId);
		}
	}

	@Nested
	@DisplayName("findAll")
	class FindAll {

		@Test
		@DisplayName("cuando el repository devuelve entidades, mapea correctamente")
		void whenRepositoryReturnsEntities_thenMapsCorrectly() {
			// Arrange
			PatientDoctorEntity entity = createEntity("1", "123", "456", "Study 1");
			when(repository.findAll()).thenReturn(List.of(entity));

			// Act
			List<PatientDoctor> result = adapter.findAll();

			// Assert
			assertThat(result).hasSize(1);
			assertThat(result.get(0).patientId()).isEqualTo("1");
			assertThat(result.get(0).doctorId()).isEqualTo("123");
			assertThat(result.get(0).studyId()).isEqualTo("456");
			assertThat(result.get(0).studyName()).isEqualTo("Study 1");
			assertThat(result.get(0).id()).isEqualTo(entity.getId());
			verify(repository).findAll();
		}
	}

	@Nested
	@DisplayName("create")
	class Create {

		@Test
		@DisplayName("guarda la entidad en el repository con los datos correctos")
		void savesEntityWithCorrectData() {
			// Arrange
			PatientDoctor patientDoctor = new PatientDoctor("1", "123", "456", "Study 1");

			// Act
			adapter.create(patientDoctor);

			// Assert
			verify(repository).save(argThat(e ->
				"1".equals(e.getPatientId())
					&& "123".equals(e.getDoctorId())
					&& "456".equals(e.getStudyId())
					&& "Study 1".equals(e.getStudyName())
			));
		}
	}

	private static PatientDoctorEntity createEntity(String patientId, String doctorId, String studyId, String studyName) {
		PatientDoctorEntity entity = new PatientDoctorEntity(patientId, doctorId, studyId, studyName);
		entity.setId(UUID.randomUUID());
		return entity;
	}
}
