package dk.cachet.carp.webservices.common.input.domain

import dk.cachet.carp.common.application.UUID
import dk.cachet.carp.common.application.data.Data
import dk.cachet.carp.common.application.data.SensorData
import kotlinx.serialization.*

@Serializable
@SerialName( "dk.glucoseapp.data.customSleepData" )
data class CustomSleepData(
    val durationMinutes: Int, // Duración del sueño
    val efficiency: Double,   // Eficiencia del sueño (0.0 a 1.0)
    override val sensorSpecificData: Data? = null
) : SensorData
{
    init {
        require( durationMinutes >= 0 ) { "Duration must be non-negative." }
    }
}