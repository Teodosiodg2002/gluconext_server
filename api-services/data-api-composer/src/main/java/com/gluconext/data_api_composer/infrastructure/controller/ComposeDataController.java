package com.gluconext.data_api_composer.infrastructure.controller;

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
    public String searchData(@RequestBody GlucoseSearchRequest request) {
        return getDataUseCase.getGlucoseData(request.getUserId(), request.getStudyId(), request.getStartDate(), request.getEndDate());
    }
}
