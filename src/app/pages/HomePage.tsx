import { Card } from '@/components/Card'

/** Placeholder until the real screens are built. It only proves the setup, fonts and tokens. */
export function HomePage() {
  return (
    <main className="mx-auto max-w-[65ch] px-4 py-16 sm:px-8">
      <h1 className="text-h1">SIWES Match</h1>
      <p className="mt-4 text-fg-muted">
        Students record what they can do. Employers get a ranked shortlist for each placement, with
        the reasons for every position written out.
      </p>

      <Card className="mt-12">
        <h2 className="text-h3">This is the project skeleton</h2>
        <p className="mt-2 text-fg-muted">
          Sign-in, profiles and matching come in the next pull requests. Until then this page checks
          that names such as Ṣọlá Adébáyọ̀ and amounts such as ₦45,000 render in one typeface, and
          that scores line up:
        </p>
        <table className="nums mt-6 w-full text-left">
          <caption className="sr-only">Sample scores</caption>
          <thead className="text-small text-fg-muted">
            <tr>
              <th scope="col" className="pb-2 font-normal">
                Candidate
              </th>
              <th scope="col" className="pb-2 text-right font-normal">
                Score
              </th>
            </tr>
          </thead>
          <tbody>
            <tr className="border-t border-line">
              <td className="py-2">Adaeze Okafor</td>
              <td className="py-2 text-right">90.8</td>
            </tr>
            <tr className="border-t border-line">
              <td className="py-2">Ṣọlá Adébáyọ̀</td>
              <td className="py-2 text-right">77.3</td>
            </tr>
            <tr className="border-t border-line">
              <td className="py-2">Ifeanyi Nwachukwu</td>
              <td className="py-2 text-right">68.8</td>
            </tr>
          </tbody>
        </table>
      </Card>
    </main>
  )
}
