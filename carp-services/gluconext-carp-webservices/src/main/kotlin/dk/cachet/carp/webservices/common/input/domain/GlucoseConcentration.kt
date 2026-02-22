package dk.cachet.carp.webservices.common.input.domain

import dk.cachet.carp.common.application.UUID
import dk.cachet.carp.common.application.data.Data
import dk.cachet.carp.common.application.data.SensorData
import kotlinx.serialization.*

// In your custom module (e.g., dk.yourproject.data)

@Serializable
@SerialName( "dk.glucoseapp.data.glucoseConcentration" ) // Your unique FQCN identifier
data class GlucoseConcentration(
    val concentrationMgDl: Double, // The actual data field
    override val sensorSpecificData: Data? = null
) : SensorData
{
    init {
        require( concentrationMgDl > 0.0 ) { "Concentration must be positive." }
    }
}
