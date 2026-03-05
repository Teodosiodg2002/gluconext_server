import { useRedirectURIs } from '@Utils/queries/auth';
import { useGenerateAnonymousAccounts } from '@Utils/queries/participants';
import { useStudyDetails, useExports, fetchExportContentAsText } from '@Utils/queries/studies';
import { patternToRegex } from '@Utils/utility';
import {
  FormHelperText,
  FormLabel,
  Grid,
  MenuItem,
  Select,
  TextField,
} from '@mui/material';
import { DatePicker, LocalizationProvider } from '@mui/x-date-pickers';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import { addDays, endOfDay, startOfDay } from 'date-fns';
import { enGB } from 'date-fns/locale/en-GB';
import { useFormik } from 'formik';
import { FormEvent, useCallback, useEffect, useRef, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import * as yup from 'yup';
import {
  CancelButton,
  DoneButton,
  ModalActions,
  ModalContent,
  ModalDescription,
  ModalTitle,
  SecondaryCellText,
  Spinner,
} from '../styles';
import { useDoctors } from '@Utils/queries/doctors';
import { useQueryClient } from '@tanstack/react-query';
import { useSnackbar } from '@Utils/snackbar';

const CSV_HEADER_USERNAME = 'username';

/** Parse CSV text and return the values of the first column (username). */
function parseUsernameColumnFromCsv(csvText: string): string[] {
  const lines = csvText.trim().split(/\r?\n/).filter(Boolean);
  if (lines.length < 2) return [];
  const header = lines[0].toLowerCase();
  const usernameIndex = header.split(',').findIndex((h) => h.trim() === CSV_HEADER_USERNAME);
  if (usernameIndex === -1) {
    return lines.slice(1).map((line) => line.split(',')[0].trim());
  }
  return lines.slice(1).map((line) => line.split(',')[usernameIndex].trim());
}

type Props = {
  open: boolean;
  onClose: () => void;
  onParticipantIdsGenerated?: (participantIds: string[], doctorId: string) => void | Promise<void>;
};

const validationSchema = yup.object({
  numberOfParticipants: yup
    .number()
    .required('Number of participants is required')
    .min(1, 'Number of participants must be at least 1')
    .max(2500, 'Number of participants must be at most 2500'),
  expiryDate: yup
    .date()
    .required('Expiry date is required')
    .min(
      addDays(startOfDay(new Date()), 1),
      'Expiry date should be in the future',
    ),
  role: yup.string().required('Role is required'),
  redirectUri: yup
    .string()
    .test('is-url', 'Redirect URI must be a valid URL', (value) => {
      try {
        new URL(value);
      } catch {
        return false;
      }
      return true;
    })
    .required('Redirect URI is required'),
  clientId: yup.string().required('Application Type is required'),
  doctor: yup.string().required('Doctor is required'),
});

const AddAnonymousParticipantsContent = ({ open, onClose, onParticipantIdsGenerated }: Props) => {
  const { id: studyId } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { setSnackbarError } = useSnackbar();

  const { data: studyDetails, isLoading: isStudyDetailsLoading } =
    useStudyDetails(studyId);
  const { data: redirectURIs, isLoading: isRedirectURIsLoading } =
    useRedirectURIs();
  const generateAnonymousAccounts = useGenerateAnonymousAccounts(studyId);
  const { data: doctors, isLoading: isDoctorsLoading } = useDoctors();
  const { data: exports = [], refetch: refetchExports } = useExports(studyId);

  const [exportIdToTrack, setExportIdToTrack] = useState<string | null>(null);
  const [isFetchingIds, setIsFetchingIds] = useState(false);
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const isMountedRef = useRef(true);
  const [preDefinedUriMap, setPreDefinedUriMap] = useState<Record<string, string>>({});
  const [notMappedClientNames, setNotMappedClientNames] = useState<string[]>([]);

  const addAnonymousParticipantFormik = useFormik({
    initialValues: {
      numberOfParticipants: 0,
      expiryDate: new Date(endOfDay(addDays(new Date(), 1))),
      role: '',
      redirectUri: '',
      clientId: '',
      doctor: '',
    },
    validationSchema,
    onSubmit: async (values) => {
      if (
        !redirectURIs[values.clientId]?.some((uri) =>
          patternToRegex(uri).test(values.redirectUri),
        )
      ) {
        addAnonymousParticipantFormik.setFieldError(
          'redirectUri',
          'Redirect URI must contain one of the predefined URIs',
        );
        return;
      }
      try {
        const exportCreated = await generateAnonymousAccounts.mutateAsync({
          participantRoleName: values.role,
          expirationSeconds: Math.floor(
            (values.expiryDate.getTime() - Date.now()) / 1000,
          ),
          amountOfAccounts: values.numberOfParticipants,
          redirectUri: values.redirectUri.toString(),
          clientId: values.clientId.toString(),
        });
        const exportId =
          exportCreated?.id ??
          (exportCreated as unknown as Record<string, unknown>)?.id as string | undefined;
        if (exportId && isMountedRef.current) {
          setExportIdToTrack(exportId);
        } else if (isMountedRef.current) {
          await new Promise((r) => setTimeout(r, 500));
          const { data: list } = await refetchExports();
          const exportsList = Array.isArray(list) ? list : [];
          const inProgress = exportsList.find(
            (e: { status?: string }) => e.status === 'IN_PROGRESS',
          );
          const newest =
            exportsList.length > 0
              ? [...exportsList].sort(
                  (a, b) =>
                    String(
                      (b as { created_at?: unknown }).created_at ?? '',
                    ).localeCompare(
                      String(
                        (a as { created_at?: unknown }).created_at ?? '',
                      ),
                    ),
                )[0]
              : null;
          const toTrack = inProgress ?? newest;
          const trackId = toTrack && (toTrack as { id?: string }).id;
          if (trackId && isMountedRef.current) {
            setExportIdToTrack(trackId);
          } else {
            onClose();
            navigate(`/studies/${studyId}/export`);
          }
        }
      } catch (error) {
        console.error(error);
      }
    },
  });

  const handleFormSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    addAnonymousParticipantFormik.handleSubmit();
  };

  useEffect(() => {
    isMountedRef.current = true;
    return () => {
      isMountedRef.current = false;
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
        pollingRef.current = null;
      }
    };
  }, []);

  useEffect(() => {
    if (!open) {
      setExportIdToTrack(null);
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
        pollingRef.current = null;
      }
    }
  }, [open]);

  const finishWithParticipantIds = useCallback(
    async (participantIds: string[], doctorId: string) => {
      if (onParticipantIdsGenerated) {
        await Promise.resolve(
          onParticipantIdsGenerated(participantIds, doctorId),
        );
      }
      setExportIdToTrack(null);
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
        pollingRef.current = null;
      }
      onClose();
      navigate(`/studies/${studyId}/export`);
    },
    [onParticipantIdsGenerated, onClose, navigate, studyId],
  );

  useEffect(() => {
    if (!exportIdToTrack || !studyId) return;

    const doctorId = addAnonymousParticipantFormik.values.doctor;

    const checkExportStatus = async () => {
      await refetchExports();
      const list = queryClient.getQueryData<typeof exports>(['exports', studyId]);
      const exp = Array.isArray(list)
        ? list.find((e: { id: string }) => e.id === exportIdToTrack)
        : undefined;
      if (!exp || !isMountedRef.current) return;
      const status = (exp as { status?: string }).status;
      if (status === 'ERROR') {
        setSnackbarError('Export failed. Please try again.');
        setExportIdToTrack(null);
        if (pollingRef.current) {
          clearInterval(pollingRef.current);
          pollingRef.current = null;
        }
        return;
      }
      if (status === 'AVAILABLE') {
        if (pollingRef.current) {
          clearInterval(pollingRef.current);
          pollingRef.current = null;
        }
        setIsFetchingIds(true);
        try {
          const csvText = await fetchExportContentAsText(
            studyId,
            exportIdToTrack,
          );
          const participantIds = parseUsernameColumnFromCsv(csvText);
          if (isMountedRef.current) {
            await finishWithParticipantIds(participantIds, doctorId);
          }
        } catch (err) {
          if (isMountedRef.current) {
            setSnackbarError('Could not read participant IDs from export.');
            setExportIdToTrack(null);
          }
        } finally {
          if (isMountedRef.current) setIsFetchingIds(false);
        }
      }
    };

    checkExportStatus();
    pollingRef.current = setInterval(() => {
      checkExportStatus();
    }, 3000);

    return () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
        pollingRef.current = null;
      }
    };
  }, [exportIdToTrack, studyId, queryClient, setSnackbarError, finishWithParticipantIds, refetchExports]);

  useEffect(() => {
    return () => {
      addAnonymousParticipantFormik.resetForm();
    };
  }, [open]);

  useEffect(() => {
    if (!redirectURIs) return;
    const studyAppClientName = Object.keys(redirectURIs).find((key) =>
      key.includes('studies-app'),
    );
    const icatClientName = Object.keys(redirectURIs).find((key) =>
      key.includes('icat'),
    );
    setNotMappedClientNames(
      Object.keys(redirectURIs).filter(
        (key) => key !== studyAppClientName && key !== icatClientName,
      ),
    );

    if (globalThis.location.host.includes('localhost')) {
      setPreDefinedUriMap({
        [studyAppClientName]: `https://app.dev.carp.dk/anonymous`,
        [icatClientName]: `http://localhost:3000/icat`,
      });
      return;
    }

    setPreDefinedUriMap({
      [studyAppClientName]: `https://app.${globalThis.location.host}/anonymous`,
      [icatClientName]: `http://${globalThis.location.host}/icat`,
    });
  }, [redirectURIs]);

  if (isStudyDetailsLoading || isRedirectURIsLoading) return null;

  if (isDoctorsLoading) return null;
  
  if (!studyDetails.protocolSnapshot) {
    return (
      <>
        <ModalTitle variant="h2" id="modal-modal-title">
          Generate participant invitation links
        </ModalTitle>
        <ModalDescription variant="h6" id="modal-modal-description">
          In order to invite anonymous participants to your study, you must set
          a protocol
        </ModalDescription>
        <ModalActions>
          <CancelButton variant="text" onClick={onClose}>
            Close
          </CancelButton>
        </ModalActions>
      </>
    );
  }

  return (
    <LocalizationProvider dateAdapter={AdapterDateFns} adapterLocale={enGB}>
      <ModalTitle variant="h2" id="modal-modal-title">
        Generate participant invitation links
      </ModalTitle>
      <ModalDescription variant="h6" id="modal-modal-description">
        Enter the details of how mow many accounts to generate.
      </ModalDescription>
      <ModalContent>
        <form onSubmit={handleFormSubmit}>
          <Grid container columnSpacing={4} rowSpacing={1} align-item="center">
            <Grid size={{ xs: 7 }}>
              <FormLabel required>Number of participants (max: 1000)</FormLabel>
              <TextField
                autoFocus
                sx={{ width: '100%' }}
                error={
                  !!addAnonymousParticipantFormik.errors.numberOfParticipants
                }
                variant="outlined"
                name="numberOfParticipants"
                type="number"
                value={
                  addAnonymousParticipantFormik.values.numberOfParticipants
                }
                onChange={(event) => {
                  const eventClone = event;
                  if (Number.parseInt(event.target.value, 10) < 1) {
                    eventClone.target.value = '1';
                  }
                  addAnonymousParticipantFormik.handleChange(eventClone);
                }}
                helperText={
                  addAnonymousParticipantFormik.touched.numberOfParticipants &&
                  addAnonymousParticipantFormik.errors.numberOfParticipants
                }
                onBlur={addAnonymousParticipantFormik.handleBlur}
              />
            </Grid>
            <Grid size={{ xs: 5 }}>
              <FormLabel required>Role</FormLabel>
              <TextField
                select
                sx={{ width: '100%' }}
                variant="outlined"
                id="role-select"
                name="role"
                error={!!addAnonymousParticipantFormik.errors.role}
                onBlur={addAnonymousParticipantFormik.handleBlur}
                helperText={addAnonymousParticipantFormik.errors.role}
                value={addAnonymousParticipantFormik.values.role}
                onChange={addAnonymousParticipantFormik.handleChange}
              >
                {studyDetails.protocolSnapshot.participantRoles
                  .toArray()
                  .map((participantRole) => (
                    <MenuItem
                      key={participantRole.role}
                      value={participantRole.role}
                    >
                      <SecondaryCellText variant="h5">
                        {participantRole.role}
                      </SecondaryCellText>
                    </MenuItem>
                  ))}
              </TextField>
            </Grid>
            <Grid size={{ xs: 12 }}>
              <FormLabel required>Expiry date</FormLabel>
              <DatePicker
                defaultValue={addAnonymousParticipantFormik.values.expiryDate}
                name="expiryDate"
                value={addAnonymousParticipantFormik.values.expiryDate}
                onChange={(value) =>
                  addAnonymousParticipantFormik.setFieldValue(
                    'expiryDate',
                    value,
                  )
                }
                slotProps={{
                  textField: {
                    error: !!addAnonymousParticipantFormik.errors.expiryDate,
                    helperText: addAnonymousParticipantFormik.errors
                      .expiryDate as string,
                    onBlur: addAnonymousParticipantFormik.handleBlur,
                    fullWidth: true,
                  },
                }}
                disablePast
              />
            </Grid>
            <Grid
              size={{
                xs: !notMappedClientNames.includes(
                  addAnonymousParticipantFormik.values.clientId,
                )
                  ? 12
                  : 6,
              }}
            >
              <FormLabel required>Application Type</FormLabel>
              <Select
                sx={{ width: '100%' }}
                error={!!addAnonymousParticipantFormik.errors.clientId}
                variant="outlined"
                name="clientId"
                type="url"
                value={addAnonymousParticipantFormik.values.clientId}
                onChange={async (value) => {
                  await addAnonymousParticipantFormik.setFieldValue(
                    'redirectUri',
                    preDefinedUriMap[value.target.value] || '',
                  );
                  addAnonymousParticipantFormik.handleChange(value);
                }}
                onBlur={addAnonymousParticipantFormik.handleBlur}
              >
                {Object.keys(redirectURIs).map((uri) => (
                  <MenuItem key={uri} value={uri}>
                    {uri}
                  </MenuItem>
                ))}
              </Select>
              {addAnonymousParticipantFormik.touched.clientId &&
                addAnonymousParticipantFormik.errors.clientId && (
                  <FormHelperText error>
                    {addAnonymousParticipantFormik.errors.clientId}
                  </FormHelperText>
                )}
            </Grid>
            <Grid
              size={{
                xs: 6,
              }}
              hidden={
                !notMappedClientNames.includes(
                  addAnonymousParticipantFormik.values.clientId,
                )
              }
            >
              <FormLabel required>Redirect URI</FormLabel>
              <TextField
                sx={{ width: '100%' }}
                error={!!addAnonymousParticipantFormik.errors.redirectUri}
                variant="outlined"
                name="redirectUri"
                type="url"
                value={addAnonymousParticipantFormik.values.redirectUri}
                onChange={addAnonymousParticipantFormik.handleChange}
                helperText={
                  addAnonymousParticipantFormik.touched.redirectUri &&
                  addAnonymousParticipantFormik.errors.redirectUri
                }
                onBlur={addAnonymousParticipantFormik.handleBlur}
              />
            </Grid>
            <Grid
              size={{
                xs: 12,
              }}
            >
              <FormLabel required>Doctor</FormLabel>
              <Select
                sx={{ width: '100%' }}
                error={!!addAnonymousParticipantFormik.errors.doctor}
                variant="outlined"
                name="doctor"
                onChange={addAnonymousParticipantFormik.handleChange}
                onBlur={addAnonymousParticipantFormik.handleBlur}
                value={addAnonymousParticipantFormik.values.doctor}
              >
                {doctors.map((doctor) => (
                  <MenuItem key={doctor.id} value={doctor.id}>
                    {doctor.name}
                  </MenuItem>
                ))}
                {addAnonymousParticipantFormik.touched.doctor &&
                  addAnonymousParticipantFormik.errors.doctor && (
                    <FormHelperText error>
                      {addAnonymousParticipantFormik.errors.doctor}
                    </FormHelperText>
                  )}
              </Select>
            </Grid>
          </Grid>
        </form>
      </ModalContent>
      <ModalActions>
        <CancelButton variant="text" onClick={onClose}>
          Cancel
        </CancelButton>
        {generateAnonymousAccounts.isPending || exportIdToTrack !== null || isFetchingIds ? (
          <DoneButton variant="contained" sx={{ elevation: 0 }} type="submit">
            <Spinner size={20} />
          </DoneButton>
        ) : (
          <DoneButton
            disabled={
              !addAnonymousParticipantFormik.dirty ||
              !addAnonymousParticipantFormik.isValid
            }
            variant="contained"
            sx={{ elevation: 0 }}
            type="submit"
            onClick={() => addAnonymousParticipantFormik.handleSubmit()}
          >
            Add
          </DoneButton>
        )}
      </ModalActions>
    </LocalizationProvider>
  );
};

export default AddAnonymousParticipantsContent;
