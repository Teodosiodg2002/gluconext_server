package com.gluconext.data_api_composer.infrastructure.adapter;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestTemplate;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;
import com.gluconext.data_api_composer.infrastructure.config.DataApiProperties;
import com.gluconext.data_api_composer.infrastructure.config.ProcessorEntry;
import com.gluconext.data_api_composer.infrastructure.dto.DataProcessorRequest;
import com.gluconext.data_api_composer.infrastructure.mapper.DataProcessorRequestMapper;

@Service
public class DataProcessorAdapter implements DataProcessorPort {
    private static final String ALL_DATA_TYPE = "all";

    private final Logger logger = LoggerFactory.getLogger(DataProcessorAdapter.class);
    private final RestTemplate restTemplate;
    private final DataApiProperties dataApiProperties;

    public DataProcessorAdapter(
        RestTemplate restTemplate,
        DataApiProperties dataApiProperties
    ) {
        this.restTemplate = restTemplate;
        this.dataApiProperties = dataApiProperties;
    }

    
    public List<Map<String, Object>> getData(DataSearchCriteria criteria) {
        DataProcessorRequest request = DataProcessorRequestMapper.fromCriteria(criteria);

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<DataProcessorRequest> requestEntity = new HttpEntity<>(request, headers);

        List<Map<String, Object>> data = new ArrayList<>();
        for (ProcessorEntry processor : dataApiProperties.getProcessors()) { 
            if (criteria.dataTypes().contains(processor.getDataType()) || criteria.dataTypes().contains(ALL_DATA_TYPE)) {
                try {
                    ResponseEntity<List<Map<String, Object>>> response = restTemplate.exchange(
                        processor.getBaseUrl() + processor.getDataPath(),
                        HttpMethod.POST,
                        requestEntity,
                        new ParameterizedTypeReference<List<Map<String, Object>>>() {}
                    );

                    List<Map<String, Object>> body = response.getBody();
                    if (body != null) {
                        data.addAll(body);
                    }
                    
                } catch (RestClientException exception) {
                    logger.error("Processor " + processor.getDataType() + " is unavailable", exception);
                }
            }
        }

        return data;
    }
}
