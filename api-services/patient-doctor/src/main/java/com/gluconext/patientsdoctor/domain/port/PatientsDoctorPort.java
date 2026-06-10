package com.gluconext.patientsdoctor.domain.port;

import java.util.List;

import com.gluconext.patientsdoctor.domain.model.PatientDoctor;

public interface PatientsDoctorPort {
    List<PatientDoctor> findAll();
    List<PatientDoctor> findByDoctorId(String doctorId);
    List<PatientDoctor> findByStudyIdAndDoctorId(String studyId, String doctorId);
    void create(PatientDoctor patientDoctor);
    void delete(String patientId, String doctorId, String studyId);
}
