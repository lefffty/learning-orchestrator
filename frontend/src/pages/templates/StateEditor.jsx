import {
  Alert,
  Button,
  Checkbox,
  FormControl,
  FormControlLabel,
  IconButton,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import DeleteOutlineRoundedIcon from '@mui/icons-material/DeleteOutlineRounded'
import DecisionEditor from './DecisionEditor.jsx'
import TransitionRuleEditor from './TransitionRuleEditor.jsx'

function StateEditor({
  states,
  catalogStates,
  decisions,
  roles,
  onChange,
  onAddState,
  onCreateState,
  onCreateDecision,
  onRemoveState,
}) {
  const usedStateIds = new Set(states.map((state) => state.state_id))
  const availableStates = catalogStates.filter((state) => !usedStateIds.has(state.state_id))

  function updateState(stateId, patch) {
    onChange(states.map((state) => (
      state.state_id === stateId ? { ...state, ...patch } : state
    )))
  }

  function toggleBeginning(stateId, beginningFlag) {
    onChange(states.map((state) => ({
      ...state,
      beginning_flag: state.state_id === stateId ? beginningFlag : false,
    })))
  }

  function addNewState(event) {
    if (event.target.value === '') return
    const stateId = Number(event.target.value)
    if (Number.isInteger(stateId)) onAddState(stateId)
  }

  return (
    <Stack spacing={2}>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1} alignItems={{ sm: 'center' }}>
        <FormControl size="small" sx={{ minWidth: 250 }}>
          <InputLabel id="add-template-state-label">Добавить состояние</InputLabel>
          <Select
            labelId="add-template-state-label"
            value=""
            label="Добавить состояние"
            onChange={addNewState}
          >
            {availableStates.map((state) => (
              <MenuItem key={state.state_id} value={state.state_id}>
                {state.name} ({state.short_name})
              </MenuItem>
            ))}
          </Select>
        </FormControl>
        <Button
          variant="outlined"
          startIcon={<AddRoundedIcon />}
          onClick={onCreateState}
        >
          Создать тип состояния
        </Button>
      </Stack>

      {!catalogStates.length && (
        <Alert severity="info">Создайте типовое состояние, чтобы добавить его в шаблон.</Alert>
      )}

      {states.map((state, index) => {
        const catalogState = catalogStates.find((item) => item.state_id === state.state_id)
        return (
          <Paper className="template-state-card" variant="outlined" key={state.state_id}>
            <Stack spacing={2}>
              <Stack direction="row" spacing={1} alignItems="center">
                <Stack sx={{ flex: 1 }}>
                  <Typography variant="h6">
                    {catalogState?.name ?? `Состояние #${state.state_id}`}
                  </Typography>
                  {catalogState?.short_name && (
                    <Typography variant="caption" color="text.secondary">
                      {catalogState.short_name}
                    </Typography>
                  )}
                </Stack>
                <FormControlLabel
                  control={(
                    <Checkbox
                      checked={state.beginning_flag}
                      onChange={(event) => toggleBeginning(state.state_id, event.target.checked)}
                    />
                  )}
                  label="Начальное"
                />
                <FormControlLabel
                  control={(
                    <Checkbox
                      checked={state.ending_flag}
                      onChange={(event) => updateState(
                        state.state_id,
                        { ending_flag: event.target.checked },
                      )}
                    />
                  )}
                  label="Конечное"
                />
                <IconButton
                  color="error"
                  aria-label={`Удалить состояние ${catalogState?.name ?? index + 1} из шаблона`}
                  onClick={() => onRemoveState(state.state_id)}
                >
                  <DeleteOutlineRoundedIcon />
                </IconButton>
              </Stack>

              <FormControl fullWidth>
                <InputLabel id={`state-roles-${state.state_id}`}>Роли с доступом</InputLabel>
                <Select
                  labelId={`state-roles-${state.state_id}`}
                  multiple
                  value={state.role_ids}
                  label="Роли с доступом"
                  onChange={(event) => updateState(
                    state.state_id,
                    { role_ids: event.target.value },
                  )}
                  renderValue={(ids) => ids
                    .map((id) => roles.find((role) => role.role_id === id)?.name ?? id)
                    .join(', ')}
                >
                  {roles.map((role) => (
                    <MenuItem key={role.role_id} value={role.role_id}>
                      {role.name}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <DecisionEditor
                decisions={decisions}
                selectedIds={state.decision_ids}
                onChange={(decisionIds) => updateState(
                  state.state_id,
                  {
                    decision_ids: decisionIds,
                    transitions: state.transitions.filter((transition) => (
                      decisionIds.includes(transition.decision_id)
                    )),
                  },
                )}
                onCreate={onCreateDecision}
              />
              <TransitionRuleEditor
                transitions={state.transitions}
                decisions={decisions.filter((decision) => (
                  state.decision_ids.includes(decision.decision_id)
                ))}
                states={catalogStates}
                includedStateIds={[...usedStateIds]}
                onTargetStateSelect={(stateId) => {
                  if (!usedStateIds.has(stateId)) onAddState(stateId)
                }}
                onChange={(transitions) => updateState(state.state_id, { transitions })}
              />
            </Stack>
          </Paper>
        )
      })}
    </Stack>
  )
}

export default StateEditor
