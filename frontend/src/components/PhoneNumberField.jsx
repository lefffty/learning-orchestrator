import { TextField } from '@mui/material'

const PHONE_PATTERN = '\\+7 \\(\\d{3}\\) \\d{3}-\\d{2}-\\d{2}'

function getNationalDigits(value) {
  const phone = String(value ?? '')
  let digits = String(value ?? '').replace(/\D/g, '')

  if (/^\s*\+7/.test(phone)) {
    digits = digits.slice(1)
    if (digits.length > 10 && /^[78]/.test(digits)) {
      digits = digits.slice(1)
    }
  } else if (digits.length > 10 && /^[78]/.test(digits)) {
    digits = digits.slice(1)
  }

  return digits.slice(0, 10)
}

function formatPhone(value) {
  const digits = getNationalDigits(value)
  if (!digits) return '+7 ('

  let formatted = `+7 (${digits.slice(0, 3)}`
  if (digits.length >= 3) formatted += ')'
  if (digits.length > 3) formatted += ` ${digits.slice(3, 6)}`
  if (digits.length > 6) formatted += `-${digits.slice(6, 8)}`
  if (digits.length > 8) formatted += `-${digits.slice(8, 10)}`
  return formatted
}

function getCaretPosition(formatted, digitsBeforeCaret) {
  let digitCount = 0
  let lastDigitPosition = 4

  for (let index = 4; index < formatted.length; index += 1) {
    if (!/\d/.test(formatted[index])) continue
    digitCount += 1
    lastDigitPosition = index + 1
    if (digitCount > digitsBeforeCaret) return index
  }

  return lastDigitPosition
}

function PhoneNumberField({ value, onChange, slotProps, ...props }) {
  const formattedValue = formatPhone(value)

  function handleChange(event) {
    const input = event.target
    const cursor = input.selectionStart ?? input.value.length
    const digitsBeforeCaret = getNationalDigits(input.value.slice(0, cursor)).length
    const nationalDigits = getNationalDigits(input.value)
    const nextValue = nationalDigits ? `+7${nationalDigits}` : ''
    const nextFormattedValue = formatPhone(nextValue)

    onChange(nextValue)

    requestAnimationFrame(() => {
      const nextCursor = getCaretPosition(nextFormattedValue, digitsBeforeCaret)
      input.setSelectionRange(nextCursor, nextCursor)
    })
  }

  return (
    <TextField
      {...props}
      type="tel"
      value={formattedValue}
      onChange={handleChange}
      placeholder="+7 (___) ___-__-__"
      slotProps={{
        ...slotProps,
        htmlInput: {
          ...slotProps?.htmlInput,
          inputMode: 'tel',
          maxLength: 18,
          pattern: PHONE_PATTERN,
          title: 'Введите номер в формате +7 (XXX) XXX-XX-XX',
        },
      }}
    />
  )
}

export default PhoneNumberField
