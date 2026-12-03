import {
  Alert,
  Box,
  Button,
  Checkbox,
  CircularProgress,
  FormControlLabel,
  Paper,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import SaveOutlinedIcon from '@mui/icons-material/SaveOutlined'
import StateEditor from './StateEditor.jsx'

function ProcessTemplateEditor({
  template,
  metadata,
  onMetadataChange,
  onSaveMetadata,
  metadataSaving,
  metadataError,
  definition,
  definitionReady,
  catalogStates,
  decisions,
  roles,
  definitionLoading,
  definitionSaving,
  definitionError,
  onDefinitionChange,
  onSaveDefinition,
  onAddState,
  onCreateState,
  onCreateDecision,
  onRemoveState,
}) {
  return (
    <Stack spacing={2.5}>
      <Paper className="template-editor-panel" elevation={0}>
        <Stack spacing={2}>
          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            justifyContent="space-between"
            alignItems={{ xs: 'stretch', sm: 'center' }}
            spacing={1}
          >
            <Box>
              <Typography variant="overline" color="primary.main">
                РЕДАКТОР ШАБЛОНА
              </Typography>
              <Typography variant="h5" component="h2" fontWeight={700}>
                {template.name}
              </Typography>
            </Box>
            <FormControlLabel
              control={(
                <Checkbox
                  checked={metadata.is_published}
                  onChange={(event) => onMetadataChange(
                    'is_published',
                    event.target.checked,
                  )}
                  color="success"
                />
              )}
              label={metadata.is_published ? 'Опубликован' : 'Черновик'}
            />
          </Stack>

          {metadataError && (
            <Alert severity="error" role="alert">{metadataError}</Alert>
          )}
          <Box component="form" onSubmit={onSaveMetadata}>
            <Stack
              direction={{ xs: 'column', md: 'row' }}
              spacing={2}
              alignItems={{ md: 'flex-start' }}
            >
              <TextField
                label="Название процесса"
                value={metadata.name}
                onChange={(event) => onMetadataChange('name', event.target.value)}
                inputProps={{ maxLength: 150 }}
                required
                fullWidth
              />
              <TextField
                label="Краткое название"
                value={metadata.short_name}
                onChange={(event) => onMetadataChange('short_name', event.target.value)}
                inputProps={{ maxLength: 50 }}
                required
                fullWidth
              />
              <TextField
                label="Версия"
                type="number"
                value={metadata.version}
                onChange={(event) => onMetadataChange('version', event.target.value)}
                inputProps={{ min: 1, step: 1 }}
                required
                sx={{ minWidth: { md: 120 } }}
              />
              <Button
                type="submit"
                variant="outlined"
                startIcon={<SaveOutlinedIcon />}
                disabled={metadataSaving}
                sx={{ minHeight: 56, flexShrink: 0 }}
              >
                {metadataSaving ? 'Сохранение...' : 'Сохранить параметры'}
              </Button>
            </Stack>
          </Box>
          <Typography variant="caption" color="text.secondary">
            Опубликованные шаблоны используются при запуске процессов. Сначала сохраните структуру,
            затем публикуйте шаблон.
          </Typography>
        </Stack>
      </Paper>

      <Paper className="template-editor-panel" elevation={0}>
        <Stack spacing={2}>
          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            justifyContent="space-between"
            alignItems={{ xs: 'stretch', sm: 'center' }}
            spacing={1}
          >
            <Box>
              <Typography variant="h6" component="h3" fontWeight={700}>
                Состояния, доступ и переходы
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Настройте допустимые решения, роли и ДНФ-условия для переходов.
              </Typography>
            </Box>
            <Button
              variant="contained"
              onClick={onSaveDefinition}
              startIcon={definitionSaving ? <CircularProgress size={16} color="inherit" /> : <SaveOutlinedIcon />}
              disabled={definitionLoading || definitionSaving || !definitionReady}
            >
              {definitionSaving ? 'Сохранение...' : 'Сохранить структуру'}
            </Button>
          </Stack>
          {definitionError && (
            <Alert severity="error" role="alert">{definitionError}</Alert>
          )}
          {definitionLoading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 5 }}>
              <CircularProgress aria-label="Загрузка структуры шаблона" />
            </Box>
          ) : (
            <StateEditor
              states={definition.process_states}
              catalogStates={catalogStates}
              decisions={decisions}
              roles={roles}
              onChange={onDefinitionChange}
              onAddState={onAddState}
              onCreateState={onCreateState}
              onCreateDecision={onCreateDecision}
              onRemoveState={onRemoveState}
            />
          )}
        </Stack>
      </Paper>
    </Stack>
  )
}

export default ProcessTemplateEditor
