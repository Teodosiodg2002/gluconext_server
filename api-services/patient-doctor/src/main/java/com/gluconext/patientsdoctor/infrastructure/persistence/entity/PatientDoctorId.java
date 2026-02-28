package com.gluconext.patientsdoctor.infrastructure.persistence.entity;

import java.io.Serializable;
import java.util.Objects;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;

/**
 * Clave primaria compuesta para la relación paciente-doctor-estudio..
 */
@Embeddable
public class PatientDoctorId implements Serializable {

    private static final long serialVersionUID = 1L;

    @Column(name = "patient_id", nullable = false, length = 36)
    private String patientId;

    @Column(name = "doctor_id", nullable = false, length = 36)
    private String doctorId;
    
    @Column(name = "study_id", nullable = false, length = 36)
    private String studyId;

    public PatientDoctorId() {
    }

    public PatientDoctorId(String patientId, String doctorId, String studyId) {
        this.patientId = patientId;
        this.doctorId = doctorId;
        this.studyId = studyId;
    }

    public String getPatientId() {
        return patientId;
    }

    public void setPatientId(String patientId) {
        this.patientId = patientId;
    }

    public String getDoctorId() {
        return doctorId;
    }

    public void setDoctorId(String doctorId) {
        this.doctorId = doctorId;
    }

    public String getStudyId() {
        return studyId;
    }

    public void setStudyId(String studyId) {
        this.studyId = studyId;
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        PatientDoctorId that = (PatientDoctorId) o;
        return Objects.equals(patientId, that.patientId) && Objects.equals(doctorId, that.doctorId) && Objects.equals(studyId, that.studyId);
    }

    @Override
    public int hashCode() {
        return Objects.hash(patientId, doctorId, studyId);
    }
}
