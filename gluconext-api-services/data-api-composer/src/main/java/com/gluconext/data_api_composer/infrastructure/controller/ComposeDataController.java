package com.gluconext.data_api_composer.infrastructure.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.data_api_composer.usecase.GetDataUseCase;

@RestController
public class ComposeDataController {
    private final GetDataUseCase getDataUseCase;

    public ComposeDataController(GetDataUseCase getDataUseCase) {
        this.getDataUseCase = getDataUseCase;
    }

    @GetMapping("/data/{userId}")
    public String getData(@PathVariable String userId) {
        System.out.println("ComposeDataController: Recibida solicitud para userId=" + userId);
        return getDataUseCase.getGlucoseData(userId);
    }
}
