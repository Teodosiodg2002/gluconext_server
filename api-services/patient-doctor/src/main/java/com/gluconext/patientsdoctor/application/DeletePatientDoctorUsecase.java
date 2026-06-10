package com.gluconext.patientsdoctor.application;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.gluconext.patientsdoctor.domain.port.PatientsDoctorPort;

@Service
public class DeletePatientDoctorUsecase {

    private final PatientsDoctorPort port;

    public DeletePatientDoctorUsecase(PatientsDoctorPort port) {
        this.port = port;
    }

    @Transactional
    public void delete(String patientId, String doctorId, String studyId) {
        port.delete(patientId, doctorId, studyId);
    }
}
