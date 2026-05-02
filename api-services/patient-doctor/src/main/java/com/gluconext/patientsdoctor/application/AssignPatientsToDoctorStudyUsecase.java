package com.gluconext.patientsdoctor.application;

import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import com.gluconext.patientsdoctor.domain.model.UserId;
import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.port.UserPort;

@Service
public class AssignPatientsToDoctorStudyUsecase {

    private static final String DOCTOR_REALM_ROLE = "doctor";

    private final CreatePatientDoctorUsecase createPatientDoctorUsecase;
    private final UserPort userPort;

    public AssignPatientsToDoctorStudyUsecase(
            CreatePatientDoctorUsecase createPatientDoctorUsecase,
            UserPort userPort) {
        this.createPatientDoctorUsecase = createPatientDoctorUsecase;
        this.userPort = userPort;
    }

    public void assign(String doctorIdRaw, String studyId, String studyName, List<String> patientIdsRaw) {
        if (patientIdsRaw == null || patientIdsRaw.isEmpty()) {
            return;
        }
        String doctorId = UserId.of(doctorIdRaw).value();
        Patient doctor = userPort.findUserById(doctorId);
        if (doctor == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Doctor no encontrado: " + doctorId);
        }
        if (doctor.roles() == null || !doctor.roles().contains(DOCTOR_REALM_ROLE)) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "El usuario indicado en doctorId no tiene rol doctor en Keycloak");
        }
        for (String rawPatient : patientIdsRaw) {
            String patientId = UserId.of(rawPatient).value();
            Patient patient = userPort.findUserById(patientId);
            if (patient == null) {
                throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Paciente no encontrado: " + patientId);
            }
            createPatientDoctorUsecase.createPatientDoctor(patientId, doctorId, studyId, studyName);
        }
    }
}
