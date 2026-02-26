package com.gluconext.patientsdoctor.infrastructure.controller;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.GetDoctorPatientsUsecase;
import com.gluconext.patientsdoctor.domain.model.PatientWithStudy;

@RestController
@RequestMapping("/api/patient-doctor")
public class GetDoctorPatientsController {

    private final GetDoctorPatientsUsecase getDoctorPatientsUsecase;

    public GetDoctorPatientsController(GetDoctorPatientsUsecase getDoctorPatientsUsecase) {
        this.getDoctorPatientsUsecase = getDoctorPatientsUsecase;
    }

    @GetMapping("/doctors/{doctorId}/patients")
    public List<PatientWithStudy> getDoctorPatients(@PathVariable String doctorId) {
        return getDoctorPatientsUsecase.call(doctorId);
    }

}
