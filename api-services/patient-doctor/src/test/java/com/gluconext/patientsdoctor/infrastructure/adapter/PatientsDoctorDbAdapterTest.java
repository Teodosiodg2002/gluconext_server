package com.gluconext.patientsdoctor.infrastructure.adapter;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.LocalDateTime;
import java.util.List;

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
			PatientDoctorEntity entity1 = createEntity("1", doctorId, "100");
			PatientDoctorEntity entity2 = createEntity("2", doctorId, "200");
			when(repository.findById_DoctorId(doctorId)).thenReturn(List.of(entity1, entity2));

			// Act
			List<PatientDoctor> result = adapter.findByDoctorId(doctorId);

			// Assert
			assertThat(result).hasSize(2);
			assertThat(result.get(0)).extracting(
				PatientDoctor::patientId,
				PatientDoctor::doctorId,
				PatientDoctor::studyId
			).containsExactly("1", doctorId, "100");
			assertThat(result.get(1)).extracting(
				PatientDoctor::patientId,
				PatientDoctor::doctorId,
				PatientDoctor::studyId
			).containsExactly("2", doctorId, "200");
			verify(repository).findById_DoctorId(doctorId);
		}

		@Test
		@DisplayName("cuando el repository devuelve lista vacía, retorna lista vacía")
		void whenRepositoryReturnsEmpty_thenReturnsEmpty() {
			// Arrange
			String doctorId = "999";
			when(repository.findById_DoctorId(doctorId)).thenReturn(List.of());

			// Act
			List<PatientDoctor> result = adapter.findByDoctorId(doctorId);

			// Assert
			assertThat(result).isEmpty();
			verify(repository).findById_DoctorId(doctorId);
		}
	}

	@Nested
	@DisplayName("findAll")
	class FindAll {

		@Test
		@DisplayName("cuando el repository devuelve entidades, mapea correctamente")
		void whenRepositoryReturnsEntities_thenMapsCorrectly() {
			PatientDoctorEntity entity = createEntity("1", "123", "456");
			when(repository.findAll()).thenReturn(List.of(entity));

			List<PatientDoctor> result = adapter.findAll();

			assertThat(result).hasSize(1);
			assertThat(result.get(0).patientId()).isEqualTo("1");
			assertThat(result.get(0).doctorId()).isEqualTo("123");
			assertThat(result.get(0).studyId()).isEqualTo("456");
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
			PatientDoctor patientDoctor = new PatientDoctor("1", "123", "456");

			// Act
			adapter.create(patientDoctor);

			// Assert
			verify(repository).save(argThat(e ->
				"1".equals(e.getPatientId())
					&& "123".equals(e.getDoctorId())
					&& "456".equals(e.getStudyId())
			));
		}
	}

	private static PatientDoctorEntity createEntity(String patientId, String doctorId, String studyId) {
		PatientDoctorEntity entity = new PatientDoctorEntity(patientId, doctorId, studyId);
		LocalDateTime now = LocalDateTime.now();
		entity.setCreatedAt(now);
		entity.setUpdatedAt(now);
		return entity;
	}
}
