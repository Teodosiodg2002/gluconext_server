package com.gluconext.patientsdoctor.infrastructure.persistence.entity;

import java.time.LocalDateTime;
import java.util.UUID;

import org.hibernate.annotations.UuidGenerator;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.PrePersist;
import jakarta.persistence.PreUpdate;
import jakarta.persistence.Table;
import jakarta.persistence.UniqueConstraint;

/**
 * Relación paciente–doctor–estudio. {@code id} es la PK de fila; los demás campos son IDs de negocio
 * (Keycloak / estudio). Unicidad lógica: (patient_id, doctor_id, study_id).
 */
@Entity
@Table(
        name = "patient_doctor",
        uniqueConstraints = @UniqueConstraint(
                name = "uq_patient_doctor_natural",
                columnNames = {"patient_id", "doctor_id", "study_id"}))
public class PatientDoctorEntity {

    @Id
    @UuidGenerator
    @Column(columnDefinition = "uuid", updatable = false, nullable = false)
    private UUID id;

    @Column(name = "patient_id", nullable = false, length = 36)
    private String patientId;

    @Column(name = "doctor_id", nullable = false, length = 36)
    private String doctorId;

    @Column(name = "study_id", nullable = false, length = 36)
    private String studyId;

    @Column(name = "study_name", nullable = false, length = 255)
    private String studyName;

    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt;

    @Column(name = "updated_at", nullable = false)
    private LocalDateTime updatedAt;

    @PrePersist
    void prePersist() {
        this.updatedAt = this.createdAt = LocalDateTime.now();
    }

    @PreUpdate
    void preUpdate() {
        this.updatedAt = LocalDateTime.now();
    }

    public PatientDoctorEntity() {
    }

    public PatientDoctorEntity(String patientId, String doctorId, String studyId, String studyName) {
        this.patientId = patientId;
        this.doctorId = doctorId;
        this.studyId = studyId;
        this.studyName = studyName;
    }

    public UUID getId() {
        return id;
    }

    public void setId(UUID id) {
        this.id = id;
    }

    public String getPatientId() {
        return patientId;
    }

    public String getDoctorId() {
        return doctorId;
    }

    public String getStudyId() {
        return studyId;
    }

    public String getStudyName() {
        return studyName;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }
}
