import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import Modal from '../components/ui/Modal'

describe('Modal', () => {
  it('renders nothing when closed', () => {
    const { container } = render(<Modal open={false} onClose={vi.fn()}>content</Modal>)
    expect(container.innerHTML).toBe('')
  })

  it('renders content when open', () => {
    render(<Modal open={true} onClose={vi.fn()}>Hello Modal</Modal>)
    expect(screen.getByText('Hello Modal')).toBeInTheDocument()
  })

  it('renders title when provided', () => {
    render(<Modal open={true} onClose={vi.fn()} title="My Title">content</Modal>)
    expect(screen.getByText('My Title')).toBeInTheDocument()
  })

  it('calls onClose on backdrop click', () => {
    const onClose = vi.fn()
    const { container } = render(<Modal open={true} onClose={onClose}>content</Modal>)
    const backdrop = container.firstElementChild as HTMLElement
    fireEvent.click(backdrop)
    expect(onClose).toHaveBeenCalledTimes(1)
  })

  it('calls onClose on Escape key', () => {
    const onClose = vi.fn()
    render(<Modal open={true} onClose={onClose}>content</Modal>)
    fireEvent.keyDown(document, { key: 'Escape' })
    expect(onClose).toHaveBeenCalledTimes(1)
  })

  it('locks body scroll when open', () => {
    render(<Modal open={true} onClose={vi.fn()}>content</Modal>)
    expect(document.body.style.overflow).toBe('hidden')
  })

  it('restores body scroll when closed', () => {
    const { rerender } = render(<Modal open={true} onClose={vi.fn()}>content</Modal>)
    rerender(<Modal open={false} onClose={vi.fn()}>content</Modal>)
    expect(document.body.style.overflow).toBe('')
  })
})
