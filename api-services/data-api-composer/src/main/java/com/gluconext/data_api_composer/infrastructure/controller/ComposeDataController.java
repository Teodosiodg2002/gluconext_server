package com.gluconext.data_api_composer.infrastructure.controller;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.data_api_composer.application.usecase.GetDataUseCase;
import com.gluconext.data_api_composer.infrastructure.controller.model.GlucoseSearchRequest;

@RestController
public class ComposeDataController {
    private final GetDataUseCase getDataUseCase;

    public ComposeDataController(GetDataUseCase getDataUseCase) {
        this.getDataUseCase = getDataUseCase;
    }

    @PostMapping("/data/search")
    public ResponseEntity<String> searchData(@RequestBody GlucoseSearchRequest request) {
        String result = getDataUseCase.getGlucoseData(request.getUserId(), request.getStudyId(), request.getStartDate(), request.getEndDate());
        return ResponseEntity.ok()
                .contentType(MediaType.APPLICATION_JSON)
                .body(result);
        }
}
