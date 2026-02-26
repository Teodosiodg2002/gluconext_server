package com.gluconext.patientsdoctor.infrastructure.persistence;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;

import com.gluconext.patientsdoctor.infrastructure.persistence.entity.PatientDoctorEntity;
import com.gluconext.patientsdoctor.infrastructure.persistence.entity.PatientDoctorId;

public interface PatientJpaRepository extends JpaRepository<PatientDoctorEntity, PatientDoctorId> {
    List<PatientDoctorEntity> findAll();
    List<PatientDoctorEntity> findById_DoctorId(String doctorId);
    PatientDoctorEntity save(PatientDoctorEntity patientDoctorEntity);
}
