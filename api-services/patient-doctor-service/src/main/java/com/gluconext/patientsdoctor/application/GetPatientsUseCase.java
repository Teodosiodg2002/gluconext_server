package com.gluconext.patientsdoctor.application;

import java.util.List;

import org.springframework.stereotype.Service;

import com.gluconext.patientsdoctor.domain.model.PatientDoctor;
import com.gluconext.patientsdoctor.domain.port.PatientsDoctorPort;

@Service
public class GetPatientsUseCase {

    private final PatientsDoctorPort _port;

    public GetPatientsUseCase(PatientsDoctorPort port) {
        this._port = port;
    }

    public List<PatientDoctor> getPatients() {
        return _port.findAll();
    }
}