package com.gluconext.patientsdoctor.infrastructure.adapter;

import java.util.List;
import java.util.stream.Collectors;

import org.springframework.stereotype.Repository;

import com.gluconext.patientsdoctor.domain.model.PatientDoctor;
import com.gluconext.patientsdoctor.domain.port.PatientsDoctorPort;
import com.gluconext.patientsdoctor.infrastructure.persistence.PatientJpaRepository;
import com.gluconext.patientsdoctor.infrastructure.persistence.entity.PatientDoctorEntity;

@Repository
public class PatientsDoctorDbAdapter implements PatientsDoctorPort {

    private final PatientJpaRepository repository;

    public PatientsDoctorDbAdapter(PatientJpaRepository repository) {
        this.repository = repository;
    }

    @Override
    public List<PatientDoctor> findAll() {
        return repository.findAll().stream()
                .map(this::toDomain)
                .collect(Collectors.toList());
    }

    @Override
    public List<PatientDoctor> findByDoctorId(String doctorId) {
        return repository.findByDoctorId(doctorId).stream()
                .map(this::toDomain)
                .collect(Collectors.toList());
    }

    @Override
    public List<PatientDoctor> findByStudyIdAndDoctorId(String studyId, String doctorId) {
        return repository.findByStudyIdAndDoctorId(studyId, doctorId).stream()
                .map(this::toDomain)
                .collect(Collectors.toList());
    }
    
    @Override
    public void create(PatientDoctor patientDoctor) {
        repository.save(toEntity(patientDoctor));
    }

    @Override
    public void delete(String patientId, String doctorId, String studyId) {
        repository.deleteByPatientIdAndDoctorIdAndStudyId(patientId, doctorId, studyId);
    }

    private PatientDoctor toDomain(PatientDoctorEntity entity) {
        return new PatientDoctor(
                entity.getId(),
                entity.getPatientId(),
                entity.getDoctorId(),
                entity.getStudyId(),
                entity.getStudyName(),
                entity.getCreatedAt(),
                entity.getUpdatedAt());
    }

    private PatientDoctorEntity toEntity(PatientDoctor patientDoctor) {
        PatientDoctorEntity entity = new PatientDoctorEntity(
                patientDoctor.patientId(),
                patientDoctor.doctorId(),
                patientDoctor.studyId(),
                patientDoctor.studyName());
        if (patientDoctor.id() != null) {
            entity.setId(patientDoctor.id());
        }
        return entity;
    }
}
