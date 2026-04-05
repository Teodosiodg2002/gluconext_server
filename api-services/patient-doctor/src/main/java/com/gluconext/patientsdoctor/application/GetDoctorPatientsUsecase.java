package com.gluconext.patientsdoctor.application;

import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Service;

import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.model.PatientDoctor;
import com.gluconext.patientsdoctor.domain.model.Study;
import com.gluconext.patientsdoctor.domain.model.PatientWithStudy;
import com.gluconext.patientsdoctor.domain.port.PatientsDoctorPort;
import com.gluconext.patientsdoctor.domain.port.UserPort;

@Service
public class GetDoctorPatientsUsecase {
    private final UserPort userPort;
    private final PatientsDoctorPort patientsDoctorPort;

    public GetDoctorPatientsUsecase(UserPort userPort, PatientsDoctorPort patientsDoctorPort) {
        this.userPort = userPort;
        this.patientsDoctorPort = patientsDoctorPort;
    }

    public List<PatientWithStudy> call(String doctorId) {
        List<PatientDoctor> patientDoctors = patientsDoctorPort.findByDoctorId(doctorId);
        List<PatientWithStudy> result = new ArrayList<>();
        for (PatientDoctor pd : patientDoctors) {
            Patient patient = userPort.findUserById(pd.patientId());
            Study study = new Study(pd.studyId(), pd.studyName());  
            if (patient != null) {
                result.add(new PatientWithStudy(pd.id(), patient, study));
            }
        }
        return result;
    }
}
