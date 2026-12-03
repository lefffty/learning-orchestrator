import {
  Alert,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Stack,
  TextField,
} from '@mui/material'
import PhoneNumberField from '../../components/PhoneNumberField.jsx'

function UserForm({ open, value, onChange, onSubmit, onClose, saving, error }) {
  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="sm"
    >
      <form onSubmit={onSubmit}>
        <DialogTitle>Редактирование пользователя</DialogTitle>
        <DialogContent>
          {error && <Alert severity="error" sx={{ mb: 2 }} role="alert">{error}</Alert>}
          <Stack spacing={2} sx={{ pt: 1 }}>
            <TextField
              label="ФИО"
              value={value.full_name}
              onChange={(event) => onChange('full_name', event.target.value)}
              inputProps={{ maxLength: 150 }}
              required
              fullWidth
            />
            <TextField
              label="Электронная почта"
              type="email"
              value={value.email}
              onChange={(event) => onChange('email', event.target.value)}
              required
              fullWidth
            />
            <PhoneNumberField
              label="Телефон"
              value={value.phone}
              onChange={(phone) => onChange('phone', phone)}
              required
              fullWidth
            />
            <TextField
              label="Специализация"
              value={value.specialization}
              onChange={(event) => onChange('specialization', event.target.value)}
              inputProps={{ maxLength: 150 }}
              required
              fullWidth
            />
          </Stack>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={onClose} disabled={saving}>Отмена</Button>
          <Button type="submit" variant="contained" disabled={saving}>
            {saving ? 'Сохранение...' : 'Сохранить'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  )
}

export default UserForm
