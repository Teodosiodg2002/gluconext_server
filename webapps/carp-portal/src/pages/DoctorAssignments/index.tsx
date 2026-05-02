import StudyPageLayout from '@Components/Layout/StudyPageLayout';
import StudyHeader from '@Components/StudyHeader';
import { useCreatePatientDoctor, useDoctors } from '@Utils/queries/doctors';
import { useParticipantsAccounts } from '@Utils/queries/participants';
import { useStudyDetails } from '@Utils/queries/studies';
import { getUri, PageType } from '@Utils/utility';
import {
  Alert,
  Box,
  Button,
  Checkbox,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';
import { ParticipantAccount } from '@carp-dk/client';
import { getKeycloakUserId } from '@Utils/participantAccountKeycloakId';
import { useMemo, useState } from 'react';
import { useParams } from 'react-router-dom';

const DoctorAssignments = () => {
  const { id: studyId } = useParams();
  const { data: studyDetails } = useStudyDetails(studyId ?? '');
  const { data: doctors = [], isLoading: isDoctorsLoading } = useDoctors();
  const { data: participantsData, isLoading: isParticipantsLoading } =
    useParticipantsAccounts(studyId ?? '');
  const createPatientDoctor = useCreatePatientDoctor();
  const [selectedDoctorId, setSelectedDoctorId] = useState('');
  const [selectedIdentities, setSelectedIdentities] = useState<Record<string, boolean>>({});
  const [errorMessage, setErrorMessage] = useState('');

  const participants = useMemo(() => {
    if (!participantsData) return [];
    return Array.isArray(participantsData)
      ? participantsData
      : participantsData.participants ?? [];
  }, [participantsData]) as ParticipantAccount[];

  const selectedParticipantIds = Object.entries(selectedIdentities)
    .filter(([, isSelected]) => isSelected)
    .map(([identity]) => identity);

  const toggleParticipant = (identity: string) => {
    setSelectedIdentities((prev) => ({
      ...prev,
      [identity]: !prev[identity],
    }));
  };

  const assignDoctor = async () => {
    if (!studyId || !studyDetails?.name || !selectedDoctorId || selectedParticipantIds.length === 0) {
      return;
    }
    setErrorMessage('');
    try {
      await createPatientDoctor.mutateAsync({
        patientIds: selectedParticipantIds,
        doctorId: selectedDoctorId,
        studyId,
        studyName: studyDetails.name,
      });
      setSelectedIdentities({});
    } catch (error) {
      setErrorMessage('No se pudo asignar el doctor a los participantes seleccionados.');
    }
  };

  const sectionName = {
    name: 'Doctor Assignments',
    uri: getUri(PageType.PARTICIPANTS),
  };

  return (
    <StudyPageLayout>
      <StudyHeader
        path={[sectionName]}
        description="Assign doctors to deployed participants."
      />
      <Box display="flex" flexDirection="column" gap={2}>
        {errorMessage && <Alert severity="error">{errorMessage}</Alert>}
        <Paper sx={{ padding: 2 }}>
          <Box display="flex" alignItems="center" gap={2} mb={2}>
            <FormControl sx={{ minWidth: 300 }}>
              <InputLabel id="doctor-select-label">Doctor</InputLabel>
              <Select
                labelId="doctor-select-label"
                label="Doctor"
                value={selectedDoctorId}
                onChange={(event) => setSelectedDoctorId(event.target.value)}
                disabled={isDoctorsLoading}
              >
                {doctors.map((doctor) => (
                  <MenuItem key={doctor.id} value={doctor.id}>
                    {doctor.name}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            <Button
              variant="contained"
              onClick={assignDoctor}
              disabled={!selectedDoctorId || selectedParticipantIds.length === 0 || createPatientDoctor.isPending}
            >
              Assign doctor
            </Button>
          </Box>

          {isParticipantsLoading ? (
            <Typography>Loading participants...</Typography>
          ) : (
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell />
                  <TableCell>Identity</TableCell>
                  <TableCell>Name</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {participants.map((participant) => {
                  const userId = getKeycloakUserId(participant);
                  const identityLabel = (participant.email ?? participant.username ?? '')
                    .trim()
                    .toLowerCase();
                  const fullName =
                    participant.firstName || participant.lastName
                      ? `${participant.firstName ?? ''} ${participant.lastName ?? ''}`.trim()
                      : '-';
                  return (
                    <TableRow key={userId}>
                      <TableCell padding="checkbox">
                        <Checkbox
                          checked={!!selectedIdentities[userId]}
                          onChange={() => toggleParticipant(userId)}
                        />
                      </TableCell>
                      <TableCell>{identityLabel}</TableCell>
                      <TableCell>{fullName}</TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </Paper>
      </Box>
    </StudyPageLayout>
  );
};

export default DoctorAssignments;
