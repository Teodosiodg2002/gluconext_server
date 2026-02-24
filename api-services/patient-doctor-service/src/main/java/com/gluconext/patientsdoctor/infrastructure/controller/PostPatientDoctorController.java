package com.gluconext.patientsdoctor.infrastructure.controller;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.AssignPatientsToDoctorStudyUseCase;
import com.gluconext.patientsdoctor.infrastructure.controller.dto.AssignPatientsToStudyRequest;

@RestController
@RequestMapping("/api/patient-doctor")
public class PostPatientDoctorController {
    private final AssignPatientsToDoctorStudyUseCase assignPatientsToDoctorStudyUseCase;

    public PostPatientDoctorController(AssignPatientsToDoctorStudyUseCase assignPatientsToDoctorStudyUseCase) {
        this.assignPatientsToDoctorStudyUseCase = assignPatientsToDoctorStudyUseCase;
    }

    @PostMapping("/patient-doctor")
    public void postPatientsDoctor(@RequestBody AssignPatientsToStudyRequest request) {
        
        System.out.println(request.getPatientIds().size());
        for (String patientId : request.getPatientIds()) {
            System.out.println(patientId);
        }
        System.out.println(request.getDoctorId());
        System.out.println(request.getStudyId());   

        assignPatientsToDoctorStudyUseCase.assign(
            request.getDoctorId(),
            request.getStudyId(),
            request.getPatientIds()
        );
    }
}
