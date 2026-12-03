import {
  Alert,
  Button,
  Chip,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'

function DecisionEditor({ decisions, selectedIds, onChange, onCreate }) {
  return (
    <Stack spacing={1}>
      <Typography variant="subtitle1" fontWeight={700}>Допустимые решения</Typography>
      <FormControl fullWidth>
        <InputLabel id="state-decisions-label">Решения</InputLabel>
        <Select
          labelId="state-decisions-label"
          multiple
          value={selectedIds}
          label="Решения"
          onChange={(event) => onChange(event.target.value)}
          renderValue={(ids) => (
            <Stack direction="row" spacing={0.75} useFlexGap flexWrap="wrap">
              {ids.map((id) => (
                <Chip
                  key={id}
                  size="small"
                  label={decisions.find((decision) => decision.decision_id === id)?.name ?? id}
                />
              ))}
            </Stack>
          )}
        >
          {decisions.map((decision) => (
            <MenuItem key={decision.decision_id} value={decision.decision_id}>
              {decision.name} ({decision.short_name})
            </MenuItem>
          ))}
        </Select>
      </FormControl>
      {!decisions.length && (
        <Alert severity="info">В каталоге пока нет типовых решений.</Alert>
      )}
      <Button
        size="small"
        startIcon={<AddRoundedIcon />}
        onClick={onCreate}
        sx={{ alignSelf: 'flex-start' }}
      >
        Создать тип решения
      </Button>
    </Stack>
  )
}

export default DecisionEditor
