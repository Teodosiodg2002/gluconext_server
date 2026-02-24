package com.gluconext.patientsdoctor.domain.port;

import java.util.List;

import com.gluconext.patientsdoctor.domain.model.Patient;

/**
 * Puerto para obtener usuarios de la arquitectura.
 */
public interface UserPort {
    List<Patient> findUsers();
}
