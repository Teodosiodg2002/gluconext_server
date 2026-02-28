package com.gluconext.patientsdoctor.domain.port;

import java.util.List;

import com.gluconext.patientsdoctor.domain.model.Patient;

public interface UserPort {
    List<Patient> findUsers();
    Patient findUserById(String id);
    String findUserIdByUsername(String username);
    List<String> resolveToUserIds(List<String> userNames);
}
