import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { useState } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import PhoneNumberField from '../components/PhoneNumberField.jsx'

afterEach(cleanup)

function ControlledPhoneNumberField({
  initialValue = '',
  onValueChange = () => {},
}) {
  const [value, setValue] = useState(initialValue)
  return (
    <PhoneNumberField
      label="Телефон"
      value={value}
      onChange={(nextValue) => {
        onValueChange(nextValue)
        setValue(nextValue)
      }}
      required
    />
  )
}

describe('PhoneNumberField', () => {
  it('formats a pasted Russian phone number and keeps the API value normalized', () => {
    const onValueChange = vi.fn()
    render(<ControlledPhoneNumberField onValueChange={onValueChange} />)
    const input = screen.getByLabelText(/Телефон/)

    fireEvent.change(input, { target: { value: '89001234567' } })

    expect(input).toHaveValue('+7 (900) 123-45-67')
    expect(onValueChange).toHaveBeenLastCalledWith('+79001234567')
  })

  it('formats an existing normalized phone number for editing', () => {
    render(<ControlledPhoneNumberField initialValue="+79990000000" />)

    expect(screen.getByLabelText(/Телефон/)).toHaveValue('+7 (999) 000-00-00')
  })

  it('accepts a number entered with the Russian trunk prefix', () => {
    render(<ControlledPhoneNumberField />)
    const input = screen.getByLabelText(/Телефон/)

    fireEvent.change(input, { target: { value: '+7 (89001234567' } })

    expect(input).toHaveValue('+7 (900) 123-45-67')
  })

  it('limits the number to ten national digits', () => {
    render(<ControlledPhoneNumberField />)
    const input = screen.getByLabelText(/Телефон/)

    fireEvent.change(input, { target: { value: '8900123456789' } })

    expect(input).toHaveValue('+7 (900) 123-45-67')
  })
})
