package com.gluconext.patientsdoctor.infrastructure.controller;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.GetDoctorsUsecase;
import com.gluconext.patientsdoctor.domain.model.Patient;

@RestController
@RequestMapping("/api/patient-doctor")
public class GetDoctorsController {
    private GetDoctorsUsecase getDoctorsUsecase;

    public GetDoctorsController(GetDoctorsUsecase getDoctorsUsecase) {
        this.getDoctorsUsecase = getDoctorsUsecase;
    }

    @GetMapping("/doctors")
    public List<Patient> getDoctors() {
        return getDoctorsUsecase.call();
    }
}
