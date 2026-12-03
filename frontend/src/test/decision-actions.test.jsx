import { afterEach, describe, expect, it, vi } from 'vitest'
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from '@testing-library/react'
import DecisionActions from '../pages/processes/DecisionActions.jsx'

vi.mock('../api/client.js', () => ({
  default: {},
  getApiErrorMessage: vi.fn((error) => error?.message ?? 'Ошибка API'),
}))

afterEach(cleanup)

describe('выбор решения процесса', () => {
  it('selects an available action and executes it with its parameters', async () => {
    const onExecute = vi.fn().mockResolvedValue(undefined)
    const actions = [
      {
        decision_id: 21,
        decision_name: 'Подтвердить заявку',
        required_parameters: ['review_result'],
        parameter_options: { review_result: ['approved', 'rejected'] },
      },
      {
        decision_id: 22,
        decision_name: 'Отклонить заявку',
        required_parameters: [],
      },
    ]

    render(
      <DecisionActions
        actions={actions}
        isFinished={false}
        onExecute={onExecute}
      />,
    )

    const chooseButton = screen.getByRole('button', { name: 'Выбрать решение' })
    expect(chooseButton).toBeDisabled()

    fireEvent.mouseDown(screen.getByRole('combobox', { name: 'Решение' }))
    fireEvent.click(await screen.findByRole('option', {
      name: 'Подтвердить заявку',
    }))
    expect(chooseButton).toBeEnabled()
    fireEvent.click(chooseButton)

    const dialog = await screen.findByRole('dialog', { name: 'Выполнить решение' })
    fireEvent.mouseDown(within(dialog).getByRole('combobox', {
      name: 'review_result',
    }))
    fireEvent.click(await screen.findByRole('option', { name: 'approved' }))
    fireEvent.click(within(dialog).getByRole('button', { name: 'Выполнить' }))

    await waitFor(() => {
      expect(onExecute).toHaveBeenCalledWith(21, { review_result: 'approved' })
    })
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
  })
})
