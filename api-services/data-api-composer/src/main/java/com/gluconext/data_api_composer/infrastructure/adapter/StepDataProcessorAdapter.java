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
import com.gluconext.data_api_composer.domain.model.StepRecord;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;
import com.gluconext.data_api_composer.infrastructure.dto.GlucoseProcessorRequest;
import com.gluconext.data_api_composer.infrastructure.dto.StepProcessorResponse;
import com.gluconext.data_api_composer.infrastructure.dto.mapper.StepRecordMapper;
import com.gluconext.data_api_composer.infrastructure.dto.mapper.GlucoseProcessorRequestMapper;

@Component
public class StepDataProcessorAdapter implements DataProcessorPort<StepRecord> {
	private final String baseUrl;
	private final RestTemplate restTemplate;

	public StepDataProcessorAdapter(
			@Value("${step.processor.base-url}") String baseUrl,
			RestTemplate restTemplate) {
		this.baseUrl = baseUrl;
		this.restTemplate = restTemplate;
	}

	@Override
	public List<StepRecord> getData(DataSearchCriteria criteria) {
		String url = baseUrl + "/api/data";
		GlucoseProcessorRequest request = GlucoseProcessorRequestMapper.fromCriteria(criteria);

		HttpHeaders headers = new HttpHeaders();
		headers.setContentType(MediaType.APPLICATION_JSON);
		HttpEntity<GlucoseProcessorRequest> requestEntity = new HttpEntity<>(request, headers);
		try {
			ResponseEntity<List<StepProcessorResponse>> response = restTemplate.exchange(
				url,
				HttpMethod.POST,
				requestEntity,
				new ParameterizedTypeReference<List<StepProcessorResponse>>() {}
			);

			List<StepProcessorResponse> body = response.getBody();
			if (body == null) {
				return List.of();
			}
			return body.stream()
				.map(StepRecordMapper::fromResponse)
				.collect(Collectors.toList());
		} catch (Exception e) {
			throw new DataUnavailableException("step", e);
		}
	}
}
