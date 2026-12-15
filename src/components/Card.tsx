import type { HTMLAttributes } from 'react'

/** A white panel that groups related content. Edges come from a thin line, not a shadow. */
export function Card({ className = '', ...rest }: HTMLAttributes<HTMLDivElement>) {
  return <div className={`rounded-lg border border-line bg-surface p-6 ${className}`} {...rest} />
}
