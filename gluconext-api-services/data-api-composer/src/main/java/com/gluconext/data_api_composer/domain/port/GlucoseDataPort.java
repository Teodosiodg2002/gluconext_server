package com.gluconext.data_api_composer.domain.port;

import com.gluconext.data_api_composer.domain.model.GlucoseCriteria;

public interface GlucoseDataPort {
    String getGlucoseData(GlucoseCriteria criteria);
}