import { useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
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
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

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
        <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap">
          {actions.map((action) => (
            <Button
              key={action.decision_id}
              variant="contained"
              startIcon={<PlayArrowRoundedIcon />}
              onClick={() => openAction(action)}
            >
              {action.decision_name}
            </Button>
          ))}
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
                {selectedAction.required_parameters.map((parameter) => (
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
                    autoFocus={selectedAction.required_parameters[0] === parameter}
                  />
                ))}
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
