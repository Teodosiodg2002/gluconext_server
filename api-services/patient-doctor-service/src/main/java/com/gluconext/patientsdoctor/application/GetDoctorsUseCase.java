package com.gluconext.patientsdoctor.application;

import java.util.List;
import java.util.stream.Collectors;

import org.springframework.stereotype.Service;

import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.port.UserPort;

@Service
public class GetDoctorsUseCase {

    private final UserPort userPort;

    public GetDoctorsUseCase(UserPort userPort) {
        this.userPort = userPort;
    }

    public List<Patient> getDoctors() {
        return userPort.findUsers().stream().filter(user -> user.roles().contains("doctor")).collect(Collectors.toList());
    }
}