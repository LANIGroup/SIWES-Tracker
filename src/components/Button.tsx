import type { ButtonHTMLAttributes } from 'react'

type Variant = 'primary' | 'secondary'

const variants: Record<Variant, string> = {
  // Primary is the one action that matters on a screen. Use it once per screen.
  primary:
    'bg-accent text-white hover:bg-accent-hover active:bg-accent-press disabled:bg-line disabled:text-fg-muted',
  secondary:
    'bg-surface text-fg border border-line-strong hover:bg-bg active:bg-line disabled:text-fg-muted',
}

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: Variant
  /** Shows progress text, keeps the button's width and blocks a second press. */
  loading?: boolean
  loadingText?: string
}

/**
 * Shared button. At least 48px tall (tap target), pointer cursor, visible focus ring,
 * and hover / pressed / disabled / loading states. Label it with a verb that names the result.
 */
export function Button({
  variant = 'primary',
  loading = false,
  loadingText = 'Working…',
  className = '',
  type = 'button',
  disabled,
  children,
  ...rest
}: ButtonProps) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      className={`inline-grid min-h-12 place-items-center rounded-md px-6 font-bold transition-colors duration-150 ease-out disabled:cursor-not-allowed ${variants[variant]} ${className}`}
      {...rest}
    >
      {/* Both labels share one grid cell so the width never jumps. */}
      <span className={`col-start-1 row-start-1 ${loading ? 'invisible' : ''}`}>{children}</span>
      <span
        aria-hidden={!loading}
        className={`col-start-1 row-start-1 ${loading ? '' : 'invisible'}`}
      >
        {loadingText}
      </span>
    </button>
  )
}
