import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import ProcessTemplatesPage from '../pages/templates/ProcessTemplatesPage.jsx'
import api from '../api/client.js'

vi.mock('../api/client.js', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    put: vi.fn(),
  },
  getApiErrorMessage: vi.fn((error) => error?.message ?? 'Ошибка API'),
}))

vi.mock('../hooks/useAdminAccess.js', () => ({
  useAdminAccess: () => ({ loading: false, isAdmin: true, error: '' }),
}))

const template = {
  type_process_id: 50,
  name: 'Шаблон обучения',
  short_name: 'LEARN',
  version: 1,
  is_published: false,
}

function renderPage() {
  return render(
    <MemoryRouter>
      <ProcessTemplatesPage />
    </MemoryRouter>,
  )
}

async function createCatalogEntry(name, shortName) {
  const dialog = await screen.findByRole('dialog')
  fireEvent.change(within(dialog).getByLabelText(/Название/), {
    target: { value: name },
  })
  fireEvent.change(within(dialog).getByLabelText(/Краткое название/), {
    target: { value: shortName },
  })
  fireEvent.click(within(dialog).getByRole('button', { name: 'Создать' }))
  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
}

beforeEach(() => {
  api.get.mockImplementation(async (path) => {
    if (path === '/templates/') return { data: [template] }
    if (path === '/type-states/') {
      return { data: [{ state_id: 90, name: 'Черновой статус', short_name: 'DRAFT' }] }
    }
    if (path === '/type-decisions/') {
      return { data: [{ decision_id: 80, name: 'Рассмотреть', short_name: 'REVIEW' }] }
    }
    if (path === '/roles/') return { data: [] }
    if (path === `/templates/${template.type_process_id}/definition`) {
      return { data: { type_process_id: template.type_process_id, process_states: [] } }
    }
    throw new Error(`Unexpected API request: GET ${path}`)
  })
  api.post.mockImplementation(async (path, data) => {
    if (path === '/type-decisions/') {
      return { data: { decision_id: 81, ...data } }
    }
    if (path === '/type-states/') {
      return { data: { state_id: 91, ...data } }
    }
    throw new Error(`Unexpected API request: POST ${path}`)
  })
})

afterEach(() => {
  cleanup()
  vi.clearAllMocks()
})

describe('независимое создание элементов каталога шаблонов', () => {
  it('creates decisions without selecting a state and leaves new states outside the selected template', async () => {
    renderPage()

    expect(await screen.findByText('Черновой статус')).toBeInTheDocument()
    expect(screen.getByText('Рассмотреть')).toBeInTheDocument()

    fireEvent.click(await screen.findByRole('button', {
      name: 'Создать типовое решение',
    }))
    await createCatalogEntry('Подтвердить заявку', 'APPROVE')
    expect(await screen.findByText('Подтвердить заявку')).toBeInTheDocument()
    expect(api.post).toHaveBeenCalledWith('/type-decisions/', {
      name: 'Подтвердить заявку',
      short_name: 'APPROVE',
    })

    fireEvent.click(screen.getByRole('button', {
      name: /Шаблон обучения, версия 1, черновик/,
    }))
    expect(await screen.findByRole('heading', {
      name: 'Состояния, доступ и переходы',
    })).toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', {
      name: 'Создать типовое состояние',
    }))
    await createCatalogEntry('Проверка заявки', 'REVIEW')

    expect(await screen.findByText('Проверка заявки')).toBeInTheDocument()
    expect(api.post).toHaveBeenCalledWith('/type-states/', {
      name: 'Проверка заявки',
      short_name: 'REVIEW',
    })
    expect(screen.queryByRole('heading', { name: 'Проверка заявки' }))
      .not.toBeInTheDocument()

    fireEvent.mouseDown(screen.getByRole('combobox', {
      name: 'Добавить состояние',
    }))
    expect(await screen.findByRole('option', {
      name: 'Проверка заявки (REVIEW)',
    })).toBeInTheDocument()
    expect(api.put).not.toHaveBeenCalled()
  })
})
