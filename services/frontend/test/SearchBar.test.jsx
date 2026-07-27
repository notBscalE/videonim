import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import SearchBar from '../src/components/SearchBar.jsx'

describe('SearchBar', () => {
  it('calls onChange as the user types', () => {
    const onChange = vi.fn()
    render(<SearchBar value="" onChange={onChange} />)
    fireEvent.change(screen.getByPlaceholderText(/search by author or tag/i), {
      target: { value: 'cat' },
    })
    expect(onChange).toHaveBeenCalledWith('cat')
  })

  it('clears the query', () => {
    const onChange = vi.fn()
    render(<SearchBar value="cat" onChange={onChange} />)
    fireEvent.click(screen.getByRole('button', { name: /clear/i }))
    expect(onChange).toHaveBeenCalledWith('')
  })
})
