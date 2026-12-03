import {
  Alert,
  Button,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  Typography,
} from '@mui/material'

function RoleAssignment({
  open,
  user,
  roles,
  roleIds,
  onChange,
  onSubmit,
  onClose,
  saving,
  error,
}) {
  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="sm"
    >
      <form onSubmit={onSubmit}>
        <DialogTitle>Роли пользователя</DialogTitle>
        <DialogContent>
          <Typography color="text.secondary" sx={{ mb: 2 }}>
            {user?.full_name} · ID {user?.person_id}
          </Typography>
          {error && <Alert severity="error" sx={{ mb: 2 }} role="alert">{error}</Alert>}
          <FormControl fullWidth>
            <InputLabel id="user-role-assignment-label">Роли</InputLabel>
            <Select
              labelId="user-role-assignment-label"
              multiple
              value={roleIds}
              label="Роли"
              onChange={(event) => onChange(event.target.value)}
              renderValue={(selected) => (
                <Stack direction="row" spacing={0.75} useFlexGap flexWrap="wrap">
                  {selected.map((roleId) => (
                    <Chip
                      key={roleId}
                      label={roles.find((role) => role.role_id === roleId)?.name ?? roleId}
                      size="small"
                    />
                  ))}
                </Stack>
              )}
            >
              {roles.map((role) => (
                <MenuItem key={role.role_id} value={role.role_id}>
                  {role.name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          {roleIds.length === 0 && (
            <Alert severity="warning" sx={{ mt: 2 }}>
              У каждого пользователя должна быть назначена хотя бы одна роль.
            </Alert>
          )}
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={onClose} disabled={saving}>Отмена</Button>
          <Button
            type="submit"
            variant="contained"
            disabled={saving || roleIds.length === 0}
          >
            {saving ? 'Сохранение...' : 'Сохранить роли'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  )
}

export default RoleAssignment
