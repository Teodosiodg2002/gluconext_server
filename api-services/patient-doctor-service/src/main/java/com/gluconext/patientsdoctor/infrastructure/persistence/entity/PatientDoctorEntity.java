package com.gluconext.patientsdoctor.infrastructure.persistence.entity;

import java.time.LocalDateTime;

import jakarta.persistence.Column;
import jakarta.persistence.EmbeddedId;
import jakarta.persistence.Entity;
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

    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt;

    @Column(name = "updated_at", nullable = false)
    private LocalDateTime updatedAt;

    public PatientDoctorEntity() {
    }

    public PatientDoctorEntity(String patientId, String doctorId) {
        this.id = new PatientDoctorId(patientId, doctorId);
    }

    public PatientDoctorEntity(PatientDoctorId id) {
        this.id = id;
    }

    public PatientDoctorId getId() {
        return id;
    }

    public void setId(PatientDoctorId id) {
        this.id = id;
    }

    public String getPatientId() {
        return id != null ? id.getPatientId() : null;
    }

    public String getDoctorId() {
        return id != null ? id.getDoctorId() : null;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }

    public void setUpdatedAt(LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }
}
