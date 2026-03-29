import { useAddParticipantByEmail } from '@Utils/queries/participants';
import { FormHelperText, FormLabel, MenuItem, Select, TextField } from '@mui/material';
import { useFormik } from 'formik';
import { useEffect } from 'react';
import { useParams } from 'react-router-dom';
import * as yup from 'yup';
import {
  CancelButton,
  DoneButton,
  ModalActions,
  ModalContent,
  ModalDescription,
  ModalTitle,
  Spinner,
} from '../styles';
import { useDoctors } from '@Utils/queries/doctors';

type Props = {
  open: boolean;
  onClose: () => void;
  /** Un participante «normal»: un único elemento, el email (el backend lo resuelve en Keycloak). */
  onParticipantsIdsGenerated?: (participantIds: string[], doctorId: string) => void | Promise<void>;
};

const validationSchema = yup.object({
  email: yup.string().required('Email is required'),
});

const AddParticipantContent = ({ open, onClose, onParticipantsIdsGenerated }: Props) => {
  const { id: studyId } = useParams();
  const { data: doctors, isLoading: isDoctorsLoading } = useDoctors();

  const addParticipant = useAddParticipantByEmail(studyId);

  const addParticipantFormik = useFormik({
    initialValues: {
      email: '',
      doctor: '',
    },
    validationSchema,
    onSubmit: async (values) => {
      await addParticipant.mutateAsync(values.email);
      if (onParticipantsIdsGenerated) {
        onParticipantsIdsGenerated([values.email.trim()], values.doctor);
      }
    },
  });

  const handleFormSubmit = (e) => {
    e.preventDefault();
    addParticipantFormik.handleSubmit();
  };

  useEffect(() => {
    return () => {
      addParticipantFormik.resetForm();
    };
  }, [open]);

  useEffect(() => {
    if (addParticipant.isSuccess) {
      onClose();
    }
  }, [addParticipant.isSuccess]);

  if (isDoctorsLoading) {
    return <Spinner />;
  }

  return (
    <>
      <ModalTitle variant="h2" id="modal-modal-title">
        Add participant
      </ModalTitle>
      <ModalDescription variant="h6" id="modal-modal-description">
        Type participant&lsquo;s email to add
      </ModalDescription>
      <ModalContent>
        <form onSubmit={handleFormSubmit}>
          <FormLabel required>Email</FormLabel>
          <TextField
            autoFocus
            error={!!addParticipantFormik.errors.email}
            variant="outlined"
            name="email"
            type="email"
            value={addParticipantFormik.values.email}
            onChange={addParticipantFormik.handleChange}
            fullWidth
            helperText={
              addParticipantFormik.touched.email &&
              addParticipantFormik.errors.email
            }
            onBlur={addParticipantFormik.handleBlur}
          />

          <FormLabel required>Doctor</FormLabel>
          <Select
            sx={{ width: '100%' }}
            error={!!addParticipantFormik.errors.doctor}
            variant="outlined"
            name="doctor"
            onChange={addParticipantFormik.handleChange}
            onBlur={addParticipantFormik.handleBlur}
            value={addParticipantFormik.values.doctor}
          >
            {doctors.map((doctor) => (
              <MenuItem key={doctor.id} value={doctor.id}>
                {doctor.name}
              </MenuItem>
            ))}
            {addParticipantFormik.touched.doctor &&
              addParticipantFormik.errors.doctor && (
                <FormHelperText error>
                  {addParticipantFormik.errors.doctor}
                </FormHelperText>
              )}
          </Select>
        </form>
      </ModalContent>
      <ModalActions>
        <CancelButton variant="text" onClick={onClose}>
          Cancel
        </CancelButton>
        <DoneButton
          disabled={
            !addParticipantFormik.dirty || !addParticipantFormik.isValid
          }
          variant="contained"
          sx={{ elevation: 0 }}
          type="submit"
          onClick={() => addParticipantFormik.handleSubmit()}
        >
          Add
        </DoneButton>
      </ModalActions>
    </>
  );
};

export default AddParticipantContent;
