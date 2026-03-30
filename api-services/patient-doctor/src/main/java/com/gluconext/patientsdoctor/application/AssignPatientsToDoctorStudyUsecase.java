package com.gluconext.patientsdoctor.application;

import java.util.List;

import org.springframework.stereotype.Service;

import com.gluconext.patientsdoctor.domain.port.UserPort;

@Service
public class AssignPatientsToDoctorStudyUsecase {

    private final CreatePatientDoctorUsecase createPatientDoctorUsecase;
    private final UserPort userPort;

    public AssignPatientsToDoctorStudyUsecase(
            CreatePatientDoctorUsecase createPatientDoctorUsecase,
            UserPort userPort) {
        this.createPatientDoctorUsecase = createPatientDoctorUsecase;
        this.userPort = userPort;
    }

    public void assign(String doctorId, String studyId, String studyName, List<String> patientUsernames) {
        if (patientUsernames == null || patientUsernames.isEmpty()) {
            return;
        }
        List<String> patientIds = userPort.resolveToUserIds(patientUsernames);
        for (String patientId : patientIds) {
            if (patientId != null) {
                createPatientDoctorUsecase.createPatientDoctor(patientId, doctorId, studyId, studyName);
            }
        }
    }
}
