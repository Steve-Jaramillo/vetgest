import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import Pagination from '../components/ui/Pagination'

describe('Pagination', () => {
  it('renders nothing for single page', () => {
    const { container } = render(<Pagination page={1} total={5} limit={20} onChange={vi.fn()} />)
    expect(container.innerHTML).toBe('')
  })

  it('shows page info text', () => {
    render(<Pagination page={1} total={50} limit={20} onChange={vi.fn()} />)
    expect(screen.getByText(/Página 1 de 3/)).toBeInTheDocument()
    expect(screen.getByText(/50 registros/)).toBeInTheDocument()
  })

  it('disables previous on first page', () => {
    render(<Pagination page={1} total={50} limit={20} onChange={vi.fn()} />)
    expect(screen.getByText('Anterior').closest('button')).toBeDisabled()
    expect(screen.getByText('Siguiente').closest('button')).not.toBeDisabled()
  })

  it('disables next on last page', () => {
    render(<Pagination page={3} total={50} limit={20} onChange={vi.fn()} />)
    expect(screen.getByText('Anterior').closest('button')).not.toBeDisabled()
    expect(screen.getByText('Siguiente').closest('button')).toBeDisabled()
  })

  it('calls onChange with previous page', () => {
    const onChange = vi.fn()
    render(<Pagination page={3} total={50} limit={20} onChange={onChange} />)
    fireEvent.click(screen.getByText('Anterior'))
    expect(onChange).toHaveBeenCalledWith(2)
  })

  it('calls onChange with next page', () => {
    const onChange = vi.fn()
    render(<Pagination page={1} total={50} limit={20} onChange={onChange} />)
    fireEvent.click(screen.getByText('Siguiente'))
    expect(onChange).toHaveBeenCalledWith(2)
  })
})
