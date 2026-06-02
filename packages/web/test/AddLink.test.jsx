import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import AddLink from '../src/components/AddLink.jsx'

describe('AddLink', () => {
  it('submits the url and a parsed list of tags', async () => {
    const onAdd = vi.fn().mockResolvedValue(undefined)
    render(<AddLink onAdd={onAdd} />)

    fireEvent.change(screen.getByPlaceholderText(/x\.com/i), {
      target: { value: 'https://x.com/a/status/1' },
    })
    fireEvent.change(screen.getByPlaceholderText(/tags/i), {
      target: { value: 'funny, cat ,, funny' },
    })
    fireEvent.click(screen.getByRole('button', { name: /save/i }))

    await waitFor(() =>
      expect(onAdd).toHaveBeenCalledWith('https://x.com/a/status/1', ['funny', 'cat', 'funny']),
    )
  })

  it('shows an error if onAdd rejects', async () => {
    const onAdd = vi.fn().mockRejectedValue(new Error('This video is already on your board'))
    render(<AddLink onAdd={onAdd} />)

    fireEvent.change(screen.getByPlaceholderText(/x\.com/i), {
      target: { value: 'https://x.com/a/status/1' },
    })
    fireEvent.click(screen.getByRole('button', { name: /save/i }))

    expect(await screen.findByText(/already on your board/i)).toBeInTheDocument()
  })
})
