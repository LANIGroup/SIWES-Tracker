import { render, screen } from '@testing-library/react'
import { Button } from '@/components/Button'

describe('Button', () => {
  it('is a plain button by default so it never submits a form by accident', () => {
    render(<Button>Save profile</Button>)
    expect(screen.getByRole('button', { name: 'Save profile' })).toHaveAttribute('type', 'button')
  })

  it('blocks a second press and shows progress while loading', () => {
    render(
      <Button loading loadingText="Saving…">
        Save profile
      </Button>,
    )
    const button = screen.getByRole('button')
    expect(button).toBeDisabled()
    expect(button).toHaveAttribute('aria-busy', 'true')
    expect(screen.getByText('Saving…')).toBeVisible()
  })
})
