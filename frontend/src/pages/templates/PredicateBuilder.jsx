import {
  Box,
  Button,
  FormControl,
  IconButton,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import DeleteOutlineRoundedIcon from '@mui/icons-material/DeleteOutlineRounded'

const operators = [
  { value: '==', label: 'равно' },
  { value: '!=', label: 'не равно' },
  { value: '>', label: 'больше' },
  { value: '>=', label: 'больше или равно' },
  { value: '<', label: 'меньше' },
  { value: '<=', label: 'меньше или равно' },
]

function PredicateBuilder({ disjunctions, onChange }) {
  function updateCondition(disjunctionIndex, conditionIndex, patch) {
    onChange(disjunctions.map((conjunction, currentDisjunction) => (
      currentDisjunction === disjunctionIndex
        ? conjunction.map((condition, currentCondition) => (
          currentCondition === conditionIndex ? { ...condition, ...patch } : condition
        ))
        : conjunction
    )))
  }

  function addCondition(disjunctionIndex) {
    onChange(disjunctions.map((conjunction, index) => (
      index === disjunctionIndex
        ? [...conjunction, {
          predicate_type: 'parameter',
          parameter_code: '',
          comparison_operator: '==',
          expected_value: '',
        }]
        : conjunction
    )))
  }

  function removeCondition(disjunctionIndex, conditionIndex) {
    onChange(disjunctions.map((conjunction, index) => (
      index === disjunctionIndex
        ? conjunction.filter((_, currentIndex) => currentIndex !== conditionIndex)
        : conjunction
    )))
  }

  function addDisjunction() {
    onChange([
      ...disjunctions,
      [{
        predicate_type: 'parameter',
        parameter_code: '',
        comparison_operator: '==',
        expected_value: '',
      }],
    ])
  }

  function removeDisjunction(disjunctionIndex) {
    onChange(disjunctions.filter((_, index) => index !== disjunctionIndex))
  }

  return (
    <Stack spacing={1.5}>
      <Typography variant="subtitle2">Условия перехода</Typography>
      <Typography variant="caption" color="text.secondary">
        Предикаты внутри группы объединяются через И, группы — через ИЛИ.
      </Typography>
      {disjunctions.map((conjunction, disjunctionIndex) => (
        <Paper
          variant="outlined"
          key={`or-${disjunctionIndex}`}
          sx={{ p: 1.5, bgcolor: 'background.default' }}
        >
          <Stack spacing={1.25}>
            <Stack direction="row" justifyContent="space-between" alignItems="center">
              <Typography variant="caption" fontWeight={700}>
                Группа {disjunctionIndex + 1} (И)
              </Typography>
              <IconButton
                size="small"
                aria-label={`Удалить группу ${disjunctionIndex + 1}`}
                onClick={() => removeDisjunction(disjunctionIndex)}
              >
                <DeleteOutlineRoundedIcon fontSize="small" />
              </IconButton>
            </Stack>
            {conjunction.map((condition, conditionIndex) => (
              <Box
                key={`and-${disjunctionIndex}-${conditionIndex}`}
                className="predicate-row"
              >
                <TextField
                  label="Код параметра"
                  value={condition.parameter_code}
                  onChange={(event) => updateCondition(
                    disjunctionIndex,
                    conditionIndex,
                    { parameter_code: event.target.value },
                  )}
                  inputProps={{ maxLength: 100 }}
                  size="small"
                  required
                />
                <FormControl size="small" required>
                  <InputLabel id={`operator-${disjunctionIndex}-${conditionIndex}`}>
                    Оператор
                  </InputLabel>
                  <Select
                    labelId={`operator-${disjunctionIndex}-${conditionIndex}`}
                    value={condition.comparison_operator}
                    label="Оператор"
                    onChange={(event) => updateCondition(
                      disjunctionIndex,
                      conditionIndex,
                      { comparison_operator: event.target.value },
                    )}
                  >
                    {operators.map((operator) => (
                      <MenuItem key={operator.value} value={operator.value}>
                        {operator.label}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
                <TextField
                  label="Ожидаемое значение"
                  value={condition.expected_value}
                  onChange={(event) => updateCondition(
                    disjunctionIndex,
                    conditionIndex,
                    { expected_value: event.target.value },
                  )}
                  size="small"
                  required
                />
                <IconButton
                  size="small"
                  aria-label="Удалить предикат"
                  onClick={() => removeCondition(disjunctionIndex, conditionIndex)}
                >
                  <DeleteOutlineRoundedIcon fontSize="small" />
                </IconButton>
              </Box>
            ))}
            <Button
              size="small"
              startIcon={<AddRoundedIcon />}
              onClick={() => addCondition(disjunctionIndex)}
              sx={{ alignSelf: 'flex-start' }}
            >
              Добавить условие И
            </Button>
          </Stack>
        </Paper>
      ))}
      <Button
        size="small"
        startIcon={<AddRoundedIcon />}
        onClick={addDisjunction}
        sx={{ alignSelf: 'flex-start' }}
      >
        Добавить группу ИЛИ
      </Button>
    </Stack>
  )
}

export default PredicateBuilder
