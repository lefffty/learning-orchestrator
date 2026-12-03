import {
  Button,
  FormControl,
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
import PredicateBuilder from './PredicateBuilder.jsx'

function TransitionRuleEditor({
  transitions,
  decisions,
  states,
  includedStateIds,
  onTargetStateSelect,
  onChange,
}) {
  function updateTransition(index, patch) {
    onChange(transitions.map((transition, currentIndex) => (
      currentIndex === index ? { ...transition, ...patch } : transition
    )))
  }

  function addTransition() {
    if (!decisions.length || !states.length) return
    const defaultTarget = states.find((state) => includedStateIds.includes(state.state_id))
      ?? states[0]
    onTargetStateSelect(defaultTarget.state_id)
    onChange([
      ...transitions,
      {
        decision_id: decisions[0].decision_id,
        target_state_id: defaultTarget.state_id,
        disjunctions: [[{
          predicate_type: 'parameter',
          parameter_code: '',
          comparison_operator: '==',
          expected_value: '',
        }]],
      },
    ])
  }

  function removeTransition(index) {
    onChange(transitions.filter((_, currentIndex) => currentIndex !== index))
  }

  return (
    <Stack spacing={1.5}>
      <Typography variant="subtitle1" fontWeight={700}>Переходы</Typography>
      {!decisions.length && (
        <Typography variant="body2" color="text.secondary">
          Сначала назначьте состоянию допустимое решение.
        </Typography>
      )}
      {transitions.map((transition, index) => (
        <Paper variant="outlined" key={`${transition.decision_id}-${index}`} sx={{ p: 2 }}>
          <Stack spacing={2}>
            <Stack direction="row" spacing={1} alignItems="center">
              <FormControl size="small" fullWidth>
                <InputLabel id={`transition-decision-${index}`}>Решение</InputLabel>
                <Select
                  labelId={`transition-decision-${index}`}
                  value={transition.decision_id}
                  label="Решение"
                  onChange={(event) => updateTransition(index, {
                    decision_id: Number(event.target.value),
                  })}
                >
                  {decisions.map((decision) => (
                    <MenuItem key={decision.decision_id} value={decision.decision_id}>
                      {decision.name}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
              <FormControl size="small" fullWidth>
                <InputLabel id={`transition-target-${index}`}>Следующее состояние</InputLabel>
                <Select
                  labelId={`transition-target-${index}`}
                  value={transition.target_state_id}
                  label="Следующее состояние"
                  onChange={(event) => {
                    const targetStateId = Number(event.target.value)
                    onTargetStateSelect(targetStateId)
                    updateTransition(index, { target_state_id: targetStateId })
                  }}
                >
                  {states.map((state) => (
                    <MenuItem key={state.state_id} value={state.state_id}>
                      {state.name}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
              <IconButton
                aria-label="Удалить переход"
                onClick={() => removeTransition(index)}
              >
                <DeleteOutlineRoundedIcon />
              </IconButton>
            </Stack>
            <PredicateBuilder
              disjunctions={transition.disjunctions}
              onChange={(disjunctions) => updateTransition(index, { disjunctions })}
            />
          </Stack>
        </Paper>
      ))}
      <Button
        variant="outlined"
        startIcon={<AddRoundedIcon />}
        onClick={addTransition}
        disabled={!decisions.length || !states.length}
        sx={{ alignSelf: 'flex-start' }}
      >
        Добавить переход
      </Button>
    </Stack>
  )
}

export default TransitionRuleEditor
