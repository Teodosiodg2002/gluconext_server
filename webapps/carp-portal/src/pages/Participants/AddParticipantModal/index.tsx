import { TabContext, TabPanel } from '@mui/lab';
import { Modal, Tab, Tabs } from '@mui/material';
import { useCallback, useState } from 'react';
import { useParams } from 'react-router-dom';
import { useStudyDetails } from '@Utils/queries/studies';
import AddAnonymousParticipantsContent from './AddAnonymousParticipantsContent';
import AddParticipantContent from './AddParticipantContent';
import { ModalBox } from './styles';
import { useCreatePatientDoctor } from '@Utils/queries/doctors';

type Props = {
  open: boolean;
  onClose: () => void;
};

const AddParticipantModal = ({ open, onClose }: Props) => {
  const [value, setValue] = useState('Participant');
  const createPatientDoctor = useCreatePatientDoctor();
  const { id: studyId } = useParams();
  const { data: studyDetails } = useStudyDetails(studyId ?? '');
  const studyName = studyDetails?.name;

  const handleChange = (event: React.SyntheticEvent, newValue: string) => {
    setValue(newValue);
  };


  const assignDoctor = useCallback(
    (participantIds: string[], doctorId: string) => {
      if (!studyId || !doctorId || participantIds.length === 0) {
        return;
      }
      createPatientDoctor.mutate({
        patientIds: participantIds,
        doctorId,
        studyId,
        studyName,
      });
    },
    [studyId, studyName, createPatientDoctor],
  );

  return (
    <Modal
      open={open}
      aria-labelledby="modal-modal-title"
      aria-describedby="modal-modal-description"
      onClose={onClose}
    >
      <ModalBox sx={{ boxShadow: 24 }}>
        <TabContext value={value}>
          <Tabs value={value} onChange={handleChange}>
            <Tab label="Add participant" value="Participant" />
            <Tab label="Add anonymous participants" value="Anonymous" />
          </Tabs>
          <TabPanel value="Participant">
            <AddParticipantContent
              open={open}
              onClose={onClose}
              onParticipantsIdsGenerated={assignDoctor}
            />
          </TabPanel>
          <TabPanel value="Anonymous">
            <AddAnonymousParticipantsContent
              open={open}
              onClose={onClose}
              onParticipantIdsGenerated={assignDoctor}
            />
          </TabPanel>
        </TabContext>
      </ModalBox>
    </Modal>
  );
};

export default AddParticipantModal;
