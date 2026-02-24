package com.gluconext.patientsdoctor.infrastructure.controller;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.CreatePatientDoctorUsecase;
import com.gluconext.patientsdoctor.infrastructure.controller.dto.PatientDoctorRequest;

@RestController
@RequestMapping("/api/patient-doctor")
public class PostPatientDoctorController {
    private CreatePatientDoctorUsecase createPatientDoctorUsecase;

    public PostPatientDoctorController(CreatePatientDoctorUsecase createPatientDoctorUsecase) {
        this.createPatientDoctorUsecase = createPatientDoctorUsecase;
    }

    @PostMapping("/patient-doctor")
    public void postPatientDoctor(@RequestBody PatientDoctorRequest patientDoctorRequest) {
        createPatientDoctorUsecase.createPatientDoctor(
            patientDoctorRequest.getPatientId(),
            patientDoctorRequest.getDoctorId(),
            patientDoctorRequest.getStudyId()
        );
    }
}
