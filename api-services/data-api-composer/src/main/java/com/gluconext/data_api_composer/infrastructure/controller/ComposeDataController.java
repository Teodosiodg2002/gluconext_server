package com.gluconext.data_api_composer.infrastructure.controller;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.application.dto.DataSearchRequest;
import com.gluconext.data_api_composer.application.dto.mapper.DataSearchMapper;
import com.gluconext.data_api_composer.application.usecase.GetDataUseCase;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.model.GlucoseRecord;

@RestController
public class ComposeDataController {
    private final GetDataUseCase getDataUseCase;

    public ComposeDataController(GetDataUseCase getDataUseCase) {
        this.getDataUseCase = getDataUseCase;
    }

    @PostMapping("/data/search")
    public ResponseEntity<ComposedDataResponse> searchData(@RequestBody DataSearchRequest request) {
        DataSearchCriteria criteria = DataSearchMapper.fromRequest(request);
        ComposedDataResponse result = getDataUseCase.getData(criteria);
        
        for(GlucoseRecord glucoseRecord : result.glucoseData()) {
            System.out.println("Glucose data: " + glucoseRecord.glucoseValue());
        }
        return ResponseEntity.ok()
                .contentType(MediaType.APPLICATION_JSON)
                .body(result);
        }
}
