from mirroring.domain.model.measurement_event import MeasurementEvent
from mirroring.domain.repository.mirroring_repository import IMirroringRepository
from mirroring.domain.repository.data_sequence_repository import IDataSequenceRepository
from mirroring.domain.services.measurement_extractor_service import MeasurementExtractorService
from mirroring.application.services import MeasurementEventPublisher
import logging

logger = logging.getLogger(__name__)

class ExecuteMirrorDataUseCase:
    """
    Caso de uso: Sincroniza los datos del stream CARP con el sistema de mirroring.
    """

    def __init__(
        self,
        event_publisher: MeasurementEventPublisher,
        mirroring_repository: IMirroringRepository,
        data_sequence_repository: IDataSequenceRepository
    ) -> None:
        self._event_publisher = event_publisher
        self._mirroring_repository = mirroring_repository
        self._data_sequence_repository = data_sequence_repository

    def execute(self):
        last_data_sequence = self._mirroring_repository.get_last_data_sequence()
        last_id = last_data_sequence.sequence_id if last_data_sequence is not None else 0

        new_data_sequences = self._data_sequence_repository.fetch(last_id)
        if not new_data_sequences or len(new_data_sequences) == 0:
            return
        
        events = []
        for data_sequence in new_data_sequences:
            
            measurements = MeasurementExtractorService().extract_measurements(data_sequence)

            for measurement in measurements:
                events.append(MeasurementEvent(
                    source_id=data_sequence.sequence_id,
                    measurement=measurement,
                ))
        
        self._event_publisher.publish(events)
        self._mirroring_repository.save_data_sequences(new_data_sequences)
        logger.debug("%s data sequences saved", len(new_data_sequences))