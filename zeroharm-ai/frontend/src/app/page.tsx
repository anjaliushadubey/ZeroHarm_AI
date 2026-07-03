const kpis = [
  { label: "Active Alerts", value: "2", tone: "text-red-700", detail: "2 critical compound risks" },
  { label: "Active Permits", value: "2", tone: "text-amber-700", detail: "2 require live condition checks" },
  { label: "Tracked Workers", value: "4", tone: "text-teal-700", detail: "3 inside hazard zones" },
  { label: "Model Status", value: "Ready", tone: "text-indigo-700", detail: "Baseline trainer available" },
];

const alerts = [
  {
    zone: "Coke Oven Battery 4",
    severity: "Critical",
    score: 100,
    reason: "CO spike, pressure deviation, hot work, maintenance, worker exposure, shift handover",
    action: "Freeze permit and dispatch gas-testing team",
  },
  {
    zone: "Tank Farm Block B",
    severity: "Critical",
    score: 100,
    reason: "LEL critical signal, confined-space permit, maintenance, worker exposure, shift handover",
    action: "Stop entry and stabilize ventilation before permit release",
  },
];

const zones = [
  { name: "Coke Oven Battery 4", score: 100, status: "Critical", color: "bg-red-600" },
  { name: "Tank Farm Block B", score: 100, status: "Critical", color: "bg-red-600" },
  { name: "Utilities Boiler House", score: 18, status: "Normal", color: "bg-emerald-500" },
  { name: "Central Control Room", score: 8, status: "Normal", color: "bg-teal-500" },
];

const modules = [
  {
    title: "Compound Risk Detection",
    text: "Correlates gas, pressure, permits, equipment state, worker exposure, shift handover, and incident history.",
  },
  {
    title: "Permit Intelligence",
    text: "Flags dangerous simultaneous operations such as hot work during abnormal gas or process trends.",
  },
  {
    title: "Emergency Response",
    text: "Prepares first-response actions, worker evacuation steps, evidence preservation, and incident report inputs.",
  },
  {
    title: "Trainable Risk Model",
    text: "Learns thresholds and feature weights from labeled real-life safety events in the backend training dataset.",
  },
];

export default function Home() {
  return (
    <main className="min-h-screen bg-[#f6f7f4] text-neutral-950">
      <header className="border-b border-neutral-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-5 py-5 sm:px-8 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-teal-700">
              Industrial Safety Intelligence
            </p>
            <h1 className="mt-1 text-3xl font-bold tracking-normal text-neutral-950">
              ZeroHarm AI
            </h1>
          </div>
          <div className="flex flex-wrap gap-2 text-sm text-neutral-600">
            <span className="rounded-md border border-neutral-200 px-3 py-2">Live Snapshot</span>
            <span className="rounded-md border border-neutral-200 px-3 py-2">FastAPI Connected</span>
            <span className="rounded-md border border-neutral-200 px-3 py-2">Training Ready</span>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl gap-6 px-5 py-6 sm:px-8 lg:grid-cols-[1.6fr_1fr]">
        <section className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {kpis.map((kpi) => (
              <article key={kpi.label} className="rounded-lg border border-neutral-200 bg-white p-4">
                <p className="text-sm font-medium text-neutral-500">{kpi.label}</p>
                <p className={`mt-3 text-3xl font-bold ${kpi.tone}`}>{kpi.value}</p>
                <p className="mt-2 text-sm text-neutral-600">{kpi.detail}</p>
              </article>
            ))}
          </div>

          <section className="rounded-lg border border-neutral-200 bg-white">
            <div className="border-b border-neutral-200 px-5 py-4">
              <h2 className="text-lg font-semibold">Compound Risk Alerts</h2>
              <p className="mt-1 text-sm text-neutral-600">
                Multi-source risk signals ranked by intervention urgency.
              </p>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[760px] border-collapse text-left text-sm">
                <thead className="bg-neutral-50 text-neutral-600">
                  <tr>
                    <th className="px-5 py-3 font-semibold">Zone</th>
                    <th className="px-5 py-3 font-semibold">Severity</th>
                    <th className="px-5 py-3 font-semibold">Score</th>
                    <th className="px-5 py-3 font-semibold">Why It Matters</th>
                    <th className="px-5 py-3 font-semibold">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {alerts.map((alert) => (
                    <tr key={alert.zone} className="border-t border-neutral-200 align-top">
                      <td className="px-5 py-4 font-medium">{alert.zone}</td>
                      <td className="px-5 py-4">
                        <span className="rounded-md bg-red-50 px-2 py-1 text-xs font-semibold text-red-700">
                          {alert.severity}
                        </span>
                      </td>
                      <td className="px-5 py-4 font-semibold">{alert.score}</td>
                      <td className="px-5 py-4 text-neutral-700">{alert.reason}</td>
                      <td className="px-5 py-4 text-neutral-700">{alert.action}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="rounded-lg border border-neutral-200 bg-white p-5">
            <div className="flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <h2 className="text-lg font-semibold">Plant Safety Heatmap</h2>
                <p className="mt-1 text-sm text-neutral-600">
                  Zone-level risk from sensors, permits, worker presence, and history.
                </p>
              </div>
              <p className="text-sm font-medium text-neutral-500">Risk score 0-100</p>
            </div>
            <div className="mt-5 grid gap-3 sm:grid-cols-2">
              {zones.map((zone) => (
                <article key={zone.name} className="rounded-lg border border-neutral-200 p-4">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <h3 className="font-semibold">{zone.name}</h3>
                      <p className="mt-1 text-sm text-neutral-600">{zone.status}</p>
                    </div>
                    <span className="text-lg font-bold">{zone.score}</span>
                  </div>
                  <div className="mt-4 h-3 rounded-full bg-neutral-100">
                    <div
                      className={`h-3 rounded-full ${zone.color}`}
                      style={{ width: `${zone.score}%` }}
                    />
                  </div>
                </article>
              ))}
            </div>
          </section>
        </section>

        <aside className="space-y-6">
          <section className="rounded-lg border border-neutral-200 bg-white p-5">
            <h2 className="text-lg font-semibold">Permit Intelligence</h2>
            <div className="mt-4 space-y-4">
              <div className="border-l-4 border-red-600 pl-4">
                <p className="font-semibold">PTW-2026-0712</p>
                <p className="mt-1 text-sm text-neutral-600">
                  Hot work in Coke Oven Battery 4 should be paused pending gas and pressure validation.
                </p>
              </div>
              <div className="border-l-4 border-orange-500 pl-4">
                <p className="font-semibold">PTW-2026-0714</p>
                <p className="mt-1 text-sm text-neutral-600">
                  Confined-space entry requires ventilation stability and continuous LEL monitoring.
                </p>
              </div>
            </div>
          </section>

          <section className="rounded-lg border border-neutral-200 bg-white p-5">
            <h2 className="text-lg font-semibold">Emergency Response</h2>
            <ol className="mt-4 space-y-3 text-sm text-neutral-700">
              <li>1. Freeze affected permits and maintenance work.</li>
              <li>2. Notify area controller, safety officer, and incident commander.</li>
              <li>3. Move exposed workers to mapped muster points.</li>
              <li>4. Preserve sensor, permit, and shift log evidence.</li>
              <li>5. Generate preliminary regulatory incident report.</li>
            </ol>
          </section>

          <section className="rounded-lg border border-neutral-200 bg-white p-5">
            <h2 className="text-lg font-semibold">Platform Modules</h2>
            <div className="mt-4 space-y-4">
              {modules.map((module) => (
                <article key={module.title}>
                  <h3 className="font-semibold text-neutral-900">{module.title}</h3>
                  <p className="mt-1 text-sm leading-6 text-neutral-600">{module.text}</p>
                </article>
              ))}
            </div>
          </section>
        </aside>
      </div>
    </main>
  );
}
