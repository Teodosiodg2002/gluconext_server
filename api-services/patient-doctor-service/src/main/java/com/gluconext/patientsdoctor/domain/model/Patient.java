package com.gluconext.patientsdoctor.domain.model;

import java.util.List;

public record Patient(
    String id, 
    String name, 
    String lastName, 
    String userName, 
    String email, 
    List<String> roles) {
}
