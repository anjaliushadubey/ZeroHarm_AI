const sections = [
  {
    title: "Overview Dashboard",
    description: "A future command center for plant-wide safety posture and operating context.",
  },
  {
    title: "Compound Risk Alerts",
    description: "Placeholder for AI-assisted detection of combined hazards across teams and zones.",
  },
  {
    title: "Plant Safety Heatmap",
    description: "A simple area reserved for visualizing risk by plant zone.",
  },
  {
    title: "Permit Intelligence",
    description: "Future workspace for permit review, conflicts, and high-risk work signals.",
  },
  {
    title: "Emergency Response",
    description: "Starter panel for incident response guidance and escalation workflows.",
  },
];

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <section className="border-b border-slate-800 bg-slate-900/70">
        <div className="mx-auto flex max-w-6xl flex-col gap-6 px-6 py-10 sm:px-8 lg:px-10">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-cyan-300">
              ET AI Hackathon 2026
            </p>
            <h1 className="mt-3 text-4xl font-bold tracking-normal text-white sm:text-5xl">
              ZeroHarm AI
            </h1>
            <p className="mt-4 max-w-3xl text-base leading-7 text-slate-300">
              AI-powered industrial safety intelligence for zero-harm operations.
              This is the initial dashboard placeholder for step-by-step MVP development.
            </p>
          </div>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-lg border border-slate-800 bg-slate-900 p-4">
              <p className="text-sm text-slate-400">System Status</p>
              <p className="mt-2 text-2xl font-semibold text-emerald-300">Setup Ready</p>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-900 p-4">
              <p className="text-sm text-slate-400">Backend</p>
              <p className="mt-2 text-2xl font-semibold text-cyan-300">FastAPI</p>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-900 p-4">
              <p className="text-sm text-slate-400">Frontend</p>
              <p className="mt-2 text-2xl font-semibold text-amber-300">Next.js</p>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-6 py-10 sm:px-8 lg:px-10">
        <div className="grid gap-4 md:grid-cols-2">
          {sections.map((section) => (
            <article
              key={section.title}
              className="rounded-lg border border-slate-800 bg-slate-900 p-5 shadow-sm"
            >
              <h2 className="text-xl font-semibold text-white">{section.title}</h2>
              <p className="mt-3 text-sm leading-6 text-slate-300">{section.description}</p>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
