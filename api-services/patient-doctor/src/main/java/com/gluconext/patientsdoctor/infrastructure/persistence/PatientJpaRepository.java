package com.gluconext.patientsdoctor.infrastructure.persistence;

import java.util.List;
import java.util.UUID;

import org.springframework.data.jpa.repository.JpaRepository;

import com.gluconext.patientsdoctor.infrastructure.persistence.entity.PatientDoctorEntity;

public interface PatientJpaRepository extends JpaRepository<PatientDoctorEntity, UUID> {

    List<PatientDoctorEntity> findByDoctorId(String doctorId);

    List<PatientDoctorEntity> findByStudyIdAndDoctorId(String studyId, String doctorId);

    void deleteByPatientIdAndDoctorIdAndStudyId(String patientId, String doctorId, String studyId);
}
