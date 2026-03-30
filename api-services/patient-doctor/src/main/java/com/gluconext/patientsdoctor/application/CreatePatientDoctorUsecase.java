package com.gluconext.patientsdoctor.application;

import org.springframework.stereotype.Service;

import com.gluconext.patientsdoctor.domain.model.PatientDoctor;
import com.gluconext.patientsdoctor.domain.port.PatientsDoctorPort;

@Service
public class CreatePatientDoctorUsecase {

    private final PatientsDoctorPort _port;

    public CreatePatientDoctorUsecase(PatientsDoctorPort port) {
        this._port = port;
    }

    public void createPatientDoctor(String patientId, String doctorId, String studyId, String studyName) {
        _port.create(
            new PatientDoctor(
                patientId, 
                doctorId, 
                studyId,
                studyName
            )
        );
    }
}
