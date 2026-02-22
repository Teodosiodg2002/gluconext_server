package dk.cachet.carp.webservices.common.input.domain

import dk.cachet.carp.common.application.UUID
import dk.cachet.carp.common.application.data.Data
import dk.cachet.carp.common.application.data.SensorData
import kotlinx.serialization.*


@Serializable
@SerialName("dk.cachet.carp.batterystate")
data class BatteryState(
    val batteryLevel: Int,
    val batteryStatus: String,
    override val sensorSpecificData: Data? = null
) : SensorData