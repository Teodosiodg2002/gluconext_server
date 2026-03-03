package com.gluconext.data_api_composer.infrastructure.adapter;

import java.util.List;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

import com.gluconext.data_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;
import com.gluconext.data_api_composer.infrastructure.dto.GlucoseProcessorRequest;
import com.gluconext.data_api_composer.infrastructure.dto.GlucoseProcessorResponse;
import com.gluconext.data_api_composer.infrastructure.dto.GlucoseRecordMapper;
import com.gluconext.data_api_composer.infrastructure.dto.mapper.GlucoseProcessorRequestMapper;

@Component
public class GlucoseDataProcessorAdapter implements DataProcessorPort<GlucoseRecord> {
    private final String baseUrl;
    private final RestTemplate restTemplate;

    public GlucoseDataProcessorAdapter(@Value("${glucose.processor.base-url}") String baseUrl) {
        this.baseUrl = baseUrl;
        this.restTemplate = new RestTemplate();
    }

    
    public List<GlucoseRecord> getData(DataSearchCriteria criteria) {
        String url = baseUrl + "/glucose-data";
        GlucoseProcessorRequest request = GlucoseProcessorRequestMapper.fromCriteria(criteria);

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<GlucoseProcessorRequest> requestEntity = new HttpEntity<>(request, headers);
        try {
            System.out.println("Calling glucose processor at: " + url);
            ResponseEntity<List<GlucoseProcessorResponse>> response = restTemplate.exchange(
                url,
                HttpMethod.POST,
                requestEntity,
                new ParameterizedTypeReference<List<GlucoseProcessorResponse>>() {}
            );

            System.out.println("Response: " + response.toString());

            List<GlucoseRecord> glucoseRecords = response.getBody().stream()
            .map(GlucoseRecordMapper::fromResponse)
            .collect(Collectors.toList());

            System.out.println("Glucose Records: " + glucoseRecords.toString());

            return glucoseRecords;
        } catch (Exception e) {
            System.err.println("Error calling glucose processor at " + url + ": " + e.getMessage());
            throw new DataUnavailableException("glucose", e);
        }
    }
}
