import { Link } from 'react-router'

export function NotFoundPage() {
  return (
    <main className="mx-auto max-w-[65ch] px-4 py-16 sm:px-8">
      <h1 className="text-h1">We can’t find that page</h1>
      <p className="mt-4 text-fg-muted">
        The link may be old, or the address may have a typing mistake.
      </p>
      <p className="mt-8">
        <Link
          to="/"
          className="inline-flex min-h-12 items-center font-bold text-accent underline underline-offset-4 hover:text-accent-hover"
        >
          Go to the home page
        </Link>
      </p>
    </main>
  )
}
