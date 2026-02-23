package com.gluconext.patientsdoctor.infrastructure.controller;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.GetPatientsUseCase;
import com.gluconext.patientsdoctor.domain.model.PatientDoctor;

@RestController
@RequestMapping("/api/doctor-patient")
public class GetPatientsController {
    private GetPatientsUseCase getPatientsUsecase;

    public GetPatientsController(GetPatientsUseCase getPatientsUsecase) {
        this.getPatientsUsecase = getPatientsUsecase;
    }

    @GetMapping("/patients")
    public List<PatientDoctor> getPatients() {
        return getPatientsUsecase.getPatients();
    }
}
