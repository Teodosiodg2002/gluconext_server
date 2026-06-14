package com.gluconext.patientsdoctor.integration;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.test.context.ActiveProfiles;

import com.gluconext.patientsdoctor.domain.model.PatientDoctor;
import com.gluconext.patientsdoctor.infrastructure.adapter.PatientsDoctorDbAdapter;
import com.gluconext.patientsdoctor.infrastructure.persistence.PatientJpaRepository;

@SpringBootTest
@ActiveProfiles("integration")
class PatientsDoctorDbAdapterIT extends AbstractPostgresIntegrationTest {

	private static final String DOCTOR_ID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa";
	private static final String PATIENT_ID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb";
	private static final String STUDY_ID = "cccccccc-cccc-cccc-cccc-cccccccccccc";

	@Autowired
	private PatientsDoctorDbAdapter adapter;

	@Autowired
	private PatientJpaRepository repository;

	@BeforeEach
	void cleanDatabase() {
		repository.deleteAll();
	}

	@Test
	@DisplayName("create persiste y findByDoctorId devuelve el registro mapeado")
	void createAndFindByDoctorId() {
		// Arrange
		adapter.create(new PatientDoctor(PATIENT_ID, DOCTOR_ID, STUDY_ID, "Estudio A"));

		// Act
		List<PatientDoctor> result = adapter.findByDoctorId(DOCTOR_ID);

		// Assert
		assertThat(result).hasSize(1);
		assertThat(result.get(0).id()).isNotNull();
		assertThat(result.get(0).patientId()).isEqualTo(PATIENT_ID);
		assertThat(result.get(0).doctorId()).isEqualTo(DOCTOR_ID);
		assertThat(result.get(0).studyId()).isEqualTo(STUDY_ID);
		assertThat(result.get(0).studyName()).isEqualTo("Estudio A");
		assertThat(result.get(0).createdAt()).isNotNull();
		assertThat(result.get(0).updatedAt()).isNotNull();
	}

	@Test
	@DisplayName("findAll devuelve todas las filas persistidas")
	void findAll_returnsPersistedRows() {
		// Arrange
		adapter.create(new PatientDoctor(PATIENT_ID, DOCTOR_ID, STUDY_ID, "Estudio A"));
		adapter.create(new PatientDoctor(
				"dddddddd-dddd-dddd-dddd-dddddddddddd",
				DOCTOR_ID,
				"eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee",
				"Estudio B"));

		// Act & Assert
		assertThat(adapter.findAll()).hasSize(2);
	}

	@Test
	@DisplayName("findByDoctorId con doctor sin asignaciones devuelve lista vacía")
	void findByDoctorId_whenNoRows_returnsEmpty() {
		// Act & Assert
		assertThat(adapter.findByDoctorId("99999999-9999-9999-9999-999999999999")).isEmpty();
	}

	@Test
	@DisplayName("la unicidad (patient_id, doctor_id, study_id) se aplica en base de datos")
	void create_duplicateNaturalKey_throwsDataIntegrityViolation() {
		// Arrange
		adapter.create(new PatientDoctor(PATIENT_ID, DOCTOR_ID, STUDY_ID, "Estudio A"));

		// Act & Assert
		assertThatThrownBy(() -> adapter.create(new PatientDoctor(PATIENT_ID, DOCTOR_ID, STUDY_ID, "Otro nombre")))
				.isInstanceOf(DataIntegrityViolationException.class);
	}

}
