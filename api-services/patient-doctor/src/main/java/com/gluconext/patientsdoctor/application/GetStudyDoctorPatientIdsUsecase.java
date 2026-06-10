package com.gluconext.patientsdoctor.application;

import java.util.List;

import org.springframework.stereotype.Service;

import com.gluconext.patientsdoctor.domain.port.PatientsDoctorPort;

@Service
public class GetStudyDoctorPatientIdsUsecase {

    private final PatientsDoctorPort port;

    public GetStudyDoctorPatientIdsUsecase(PatientsDoctorPort port) {
        this.port = port;
    }

    public List<String> call(String studyId, String doctorId) {
        return port.findByStudyIdAndDoctorId(studyId, doctorId).stream()
                .map(pd -> pd.patientId())
                .toList();
    }
}
