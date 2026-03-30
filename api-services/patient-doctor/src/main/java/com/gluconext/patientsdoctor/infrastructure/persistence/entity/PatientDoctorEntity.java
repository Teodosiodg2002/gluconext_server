package com.gluconext.patientsdoctor.infrastructure.persistence.entity;

import java.time.LocalDateTime;

import jakarta.persistence.Column;
import jakarta.persistence.EmbeddedId;
import jakarta.persistence.Entity;
import jakarta.persistence.PrePersist;
import jakarta.persistence.PreUpdate;
import jakarta.persistence.Table;

/**
 * Relación paciente-doctor. La clave primaria es (patient_id, doctor_id).
 * Ambos IDs son los identificadores de usuario en Keycloak.
 */
@Entity
@Table(name = "patient_doctor")
public class PatientDoctorEntity {

    @EmbeddedId
    private PatientDoctorId id;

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
        this.id = new PatientDoctorId(patientId, doctorId, studyId);
        this.studyName = studyName;
    }

    public PatientDoctorEntity(PatientDoctorId id) {
        this.id = id;
    }

    public PatientDoctorId getId() {
        return id;
    }

    public String getPatientId() {
        return id != null ? id.getPatientId() : null;
    }

    public String getDoctorId() {
        return id != null ? id.getDoctorId() : null;
    }

    public String getStudyId() {
        return id != null ? id.getStudyId() : null;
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
