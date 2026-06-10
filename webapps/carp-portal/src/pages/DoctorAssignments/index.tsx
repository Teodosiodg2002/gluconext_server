import StudyPageLayout from '@Components/Layout/StudyPageLayout';
import StudyHeader from '@Components/StudyHeader';
import {
  useCreatePatientDoctor,
  useDeletePatientDoctor,
  useDoctors,
  useStudyDoctorAssignments,
} from '@Utils/queries/doctors';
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
import { useEffect, useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useParams } from 'react-router-dom';

const DoctorAssignments = () => {
  const { t } = useTranslation();
  const { id: studyId } = useParams();
  const { data: studyDetails } = useStudyDetails(studyId ?? '');
  const { data: doctors = [], isLoading: isDoctorsLoading } = useDoctors();
  const { data: participantsData, isLoading: isParticipantsLoading } =
    useParticipantsAccounts(studyId ?? '');
  const [selectedDoctorId, setSelectedDoctorId] = useState('');
  const { data: assignedPatientIds = [], isLoading: isAssignmentsLoading } =
    useStudyDoctorAssignments(studyId ?? '', selectedDoctorId);
  const createPatientDoctor = useCreatePatientDoctor();
  const deletePatientDoctor = useDeletePatientDoctor();
  const [selectedIdentities, setSelectedIdentities] = useState<Record<string, boolean>>({});
  const [errorMessage, setErrorMessage] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  const participants = useMemo(() => {
    if (!participantsData) return [];
    return Array.isArray(participantsData)
      ? participantsData
      : participantsData.participants ?? [];
  }, [participantsData]) as ParticipantAccount[];

  const assignedSet = useMemo(
    () => new Set(assignedPatientIds),
    [assignedPatientIds],
  );

  useEffect(() => {
    if (!selectedDoctorId || !studyId || isAssignmentsLoading) {
      return;
    }
    const next: Record<string, boolean> = {};
    for (const patientId of assignedPatientIds) {
      next[patientId] = true;
    }
    setSelectedIdentities(next);
  }, [assignedPatientIds, isAssignmentsLoading, selectedDoctorId, studyId]);

  const selectedParticipantIds = Object.entries(selectedIdentities)
    .filter(([, isSelected]) => isSelected)
    .map(([identity]) => identity);

  const hasChanges = useMemo(() => {
    const current = new Set(selectedParticipantIds);
    if (current.size !== assignedSet.size) {
      return true;
    }
    for (const id of current) {
      if (!assignedSet.has(id)) {
        return true;
      }
    }
    return false;
  }, [assignedSet, selectedParticipantIds]);

  const toggleParticipant = (identity: string) => {
    setSuccessMessage('');
    setSelectedIdentities((prev) => ({
      ...prev,
      [identity]: !prev[identity],
    }));
  };

  const saveAssignments = async () => {
    if (!studyId || !studyDetails?.name || !selectedDoctorId || !hasChanges) {
      return;
    }
    setErrorMessage('');
    setSuccessMessage('');

    const currentSelected = new Set(selectedParticipantIds);
    const toAdd = selectedParticipantIds.filter((id) => !assignedSet.has(id));
    const toRemove = assignedPatientIds.filter((id) => !currentSelected.has(id));

    try {
      if (toAdd.length > 0) {
        await createPatientDoctor.mutateAsync({
          patientIds: toAdd,
          doctorId: selectedDoctorId,
          studyId,
          studyName: studyDetails.name,
        });
      }
      if (toRemove.length > 0) {
        await deletePatientDoctor.mutateAsync({
          patientIds: toRemove,
          doctorId: selectedDoctorId,
          studyId,
        });
      }
      setSuccessMessage(t('doctor_assignments:messages.save_success'));
    } catch {
      setErrorMessage(t('doctor_assignments:messages.save_error'));
    }
  };

  const isSaving = createPatientDoctor.isPending || deletePatientDoctor.isPending;
  const isTableLoading =
    isParticipantsLoading || (Boolean(selectedDoctorId) && isAssignmentsLoading);

  const sectionName = {
    name: t('doctor_assignments:title'),
    uri: getUri(PageType.PARTICIPANTS),
  };

  return (
    <StudyPageLayout>
      <StudyHeader
        path={[sectionName]}
        description={t('doctor_assignments:description')}
      />
      <Box display="flex" flexDirection="column" gap={2}>
        {errorMessage && <Alert severity="error">{errorMessage}</Alert>}
        {successMessage && <Alert severity="success">{successMessage}</Alert>}
        <Paper sx={{ padding: 2 }}>
          <Box display="flex" alignItems="center" gap={2} mb={2}>
            <FormControl sx={{ minWidth: 300 }}>
              <InputLabel id="doctor-select-label">
                {t('doctor_assignments:doctor_label')}
              </InputLabel>
              <Select
                labelId="doctor-select-label"
                label={t('doctor_assignments:doctor_label')}
                value={selectedDoctorId}
                onChange={(event) => {
                  setSelectedDoctorId(event.target.value);
                  setSuccessMessage('');
                  setErrorMessage('');
                }}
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
              onClick={saveAssignments}
              disabled={!selectedDoctorId || !hasChanges || isSaving}
            >
              {t('doctor_assignments:save')}
            </Button>
          </Box>

          {!selectedDoctorId ? (
            <Typography color="text.secondary">
              {t('doctor_assignments:select_doctor_hint')}
            </Typography>
          ) : isTableLoading ? (
            <Typography>{t('doctor_assignments:loading_participants')}</Typography>
          ) : (
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell />
                  <TableCell>{t('doctor_assignments:table.identity')}</TableCell>
                  <TableCell>{t('doctor_assignments:table.name')}</TableCell>
                  <TableCell>{t('doctor_assignments:table.status')}</TableCell>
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
                      : t('doctor_assignments:empty_name');
                  const isAssigned = assignedSet.has(userId);
                  const isChecked = !!selectedIdentities[userId];
                  return (
                    <TableRow
                      key={userId}
                      selected={isAssigned}
                      sx={isAssigned ? { backgroundColor: 'action.hover' } : undefined}
                    >
                      <TableCell padding="checkbox">
                        <Checkbox
                          checked={isChecked}
                          onChange={() => toggleParticipant(userId)}
                        />
                      </TableCell>
                      <TableCell>{identityLabel}</TableCell>
                      <TableCell>{fullName}</TableCell>
                      <TableCell>
                        {isAssigned
                          ? t('doctor_assignments:status.assigned')
                          : t('doctor_assignments:status.not_assigned')}
                      </TableCell>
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
