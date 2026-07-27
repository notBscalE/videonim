import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

// Avoid loading the real X widget (no network in tests); leave the embed pending.
vi.mock('../src/twitter.js', () => ({
  load_twitter_widgets: () => new Promise(() => {}),
}))

import LinkCard from '../src/components/LinkCard.jsx'

const link = {
  id: 1,
  url: 'https://x.com/avisol2025/status/123?s=20',
  author: 'avisol2025',
  tweet_id: '123',
  tags: ['funny', 'cat'],
  created_at: '2026-06-02T10:00:00Z',
}

beforeEach(() => {
  Object.defineProperty(navigator, 'clipboard', {
    value: { writeText: vi.fn().mockResolvedValue(undefined) },
    configurable: true,
  })
})

describe('LinkCard', () => {
  it('renders the author and tags', () => {
    render(<LinkCard link={link} onDelete={vi.fn()} onUpdate={vi.fn()} onTagClick={vi.fn()} />)
    expect(screen.getByText('@avisol2025')).toBeInTheDocument()
    expect(screen.getByText('#funny')).toBeInTheDocument()
    expect(screen.getByText('#cat')).toBeInTheDocument()
  })

  it('copies the canonical post-video link', async () => {
    render(<LinkCard link={link} onDelete={vi.fn()} onUpdate={vi.fn()} onTagClick={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: /copy link/i }))
    await waitFor(() =>
      expect(navigator.clipboard.writeText).toHaveBeenCalledWith(
        'https://x.com/avisol2025/status/123/video/1',
      ),
    )
  })

  it('filters by a tag when clicked', () => {
    const onTagClick = vi.fn()
    render(<LinkCard link={link} onDelete={vi.fn()} onUpdate={vi.fn()} onTagClick={onTagClick} />)
    fireEvent.click(screen.getByText('#funny'))
    expect(onTagClick).toHaveBeenCalledWith('funny')
  })

  it('deletes the link', () => {
    const onDelete = vi.fn()
    render(<LinkCard link={link} onDelete={onDelete} onUpdate={vi.fn()} onTagClick={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: /delete/i }))
    expect(onDelete).toHaveBeenCalledWith(1)
  })

  it('edits tags and saves the normalized list', async () => {
    const onUpdate = vi.fn().mockResolvedValue(undefined)
    render(<LinkCard link={link} onDelete={vi.fn()} onUpdate={onUpdate} onTagClick={vi.fn()} />)

    fireEvent.click(screen.getByRole('button', { name: /edit tags/i }))
    const input = screen.getByLabelText(/edit tags/i)
    expect(input).toHaveValue('funny, cat')

    fireEvent.change(input, { target: { value: 'a, b' } })
    fireEvent.click(screen.getByRole('button', { name: /save/i }))

    await waitFor(() => expect(onUpdate).toHaveBeenCalledWith(1, ['a', 'b']))
  })
})
