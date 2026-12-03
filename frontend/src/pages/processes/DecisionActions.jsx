import { useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded'
import PlayArrowRoundedIcon from '@mui/icons-material/PlayArrowRounded'
import { getApiErrorMessage } from '../../api/client.js'

function DecisionActions({ actions, isFinished, onExecute }) {
  const [selectedAction, setSelectedAction] = useState(null)
  const [parameters, setParameters] = useState({})
  const [selectedDecisionId, setSelectedDecisionId] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const selectedDecision = actions.find(
    (action) => String(action.decision_id) === selectedDecisionId,
  )

  function openAction(action) {
    setSelectedAction(action)
    setParameters(Object.fromEntries(
      action.required_parameters.map((parameter) => [parameter, '']),
    ))
    setError('')
  }

  function closeAction() {
    if (submitting) return
    setSelectedAction(null)
    setError('')
  }

  async function submitAction(event) {
    event.preventDefault()
    if (!selectedAction) return

    const missingParameter = selectedAction.required_parameters.find(
      (parameter) => !parameters[parameter]?.trim(),
    )
    if (missingParameter) {
      setError(`Заполните параметр «${missingParameter}»`)
      return
    }

    setError('')
    setSubmitting(true)
    try {
      await onExecute(selectedAction.decision_id, parameters)
      setSelectedAction(null)
      setSelectedDecisionId('')
    } catch (requestError) {
      setError(getApiErrorMessage(requestError))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Stack spacing={1.5}>
      <Typography variant="h6" component="h3" fontWeight={700}>
        Доступные решения
      </Typography>
      {isFinished ? (
        <Alert severity="success">Процесс завершён — переходы больше недоступны.</Alert>
      ) : actions.length ? (
        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          spacing={1.5}
          sx={{ alignItems: { sm: 'center' } }}
        >
          <FormControl fullWidth size="small">
            <InputLabel id="workflow-decision-label">Решение</InputLabel>
            <Select
              labelId="workflow-decision-label"
              label="Решение"
              value={selectedDecision ? selectedDecisionId : ''}
              onChange={(event) => setSelectedDecisionId(event.target.value)}
            >
              {actions.map((action) => (
                <MenuItem
                  key={action.decision_id}
                  value={String(action.decision_id)}
                >
                  {action.decision_name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <Button
            variant="contained"
            startIcon={<PlayArrowRoundedIcon />}
            onClick={() => selectedDecision && openAction(selectedDecision)}
            disabled={!selectedDecision}
            sx={{ flexShrink: 0 }}
          >
            Выбрать решение
          </Button>
        </Stack>
      ) : (
        <Alert severity="info">
          Сейчас нет решений, доступных вашей роли в этом состоянии.
        </Alert>
      )}

      <Dialog
        open={Boolean(selectedAction)}
        onClose={closeAction}
        fullWidth
        maxWidth="sm"
      >
        <Box component="form" onSubmit={submitAction}>
          <DialogTitle>Выполнить решение</DialogTitle>
          <DialogContent>
            <Typography fontWeight={700} sx={{ mb: 2 }}>
              {selectedAction?.decision_name}
            </Typography>
            {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
            {selectedAction?.required_parameters.length ? (
              <Stack spacing={2} sx={{ pt: 1 }}>
                {selectedAction.required_parameters.map((parameter, index) => {
                  const options = selectedAction.parameter_options?.[parameter] ?? []
                  if (!options.length) {
                    return (
                      <TextField
                        key={parameter}
                        label={parameter}
                        value={parameters[parameter] ?? ''}
                        onChange={(event) => setParameters((current) => ({
                          ...current,
                          [parameter]: event.target.value,
                        }))}
                        required
                        fullWidth
                        autoFocus={index === 0}
                      />
                    )
                  }

                  const labelId = `workflow-parameter-${index}-label`
                  return (
                    <FormControl key={parameter} fullWidth required>
                      <InputLabel id={labelId}>{parameter}</InputLabel>
                      <Select
                        labelId={labelId}
                        label={parameter}
                        value={parameters[parameter] ?? ''}
                        onChange={(event) => setParameters((current) => ({
                          ...current,
                          [parameter]: event.target.value,
                        }))}
                        autoFocus={index === 0}
                      >
                        {options.map((option) => (
                          <MenuItem key={option} value={option}>
                            {option}
                          </MenuItem>
                        ))}
                      </Select>
                    </FormControl>
                  )
                })}
              </Stack>
            ) : (
              <Typography color="text.secondary">
                Для этого решения не требуются дополнительные параметры.
              </Typography>
            )}
          </DialogContent>
          <DialogActions sx={{ px: 3, pb: 2.5 }}>
            <Button onClick={closeAction} disabled={submitting}>Отмена</Button>
            <Button
              type="submit"
              variant="contained"
              startIcon={<ArrowForwardRoundedIcon />}
              disabled={submitting}
            >
              {submitting ? 'Выполнение...' : 'Выполнить'}
            </Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Stack>
  )
}

export default DecisionActions
