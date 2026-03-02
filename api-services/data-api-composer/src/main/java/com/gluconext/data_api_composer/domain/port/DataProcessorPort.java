package com.gluconext.data_api_composer.domain.port;

import java.util.List;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;

public interface DataProcessorPort<T>{
    List<T> getData(DataSearchCriteria criteria);
}