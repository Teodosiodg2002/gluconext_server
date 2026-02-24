package com.gluconext.patientsdoctor.domain.port;

import java.util.List;

import com.gluconext.patientsdoctor.domain.model.PatientDoctor;

public interface PatientsDoctorPort {
    List<PatientDoctor> findAll();
    void create(PatientDoctor patientDoctor);
}
