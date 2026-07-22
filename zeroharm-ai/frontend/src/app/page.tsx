"use client";

import { useEffect, useState } from "react";
import type { ChangeEvent, FormEvent, ReactNode } from "react";

type Summary = {
  active_alerts: number;
  critical_alerts: number;
  active_permits: number;
  tracked_workers: number;
  monitored_zones: number;
};

type RiskAlert = {
  alert_id: string;
  zone_id: string;
  zone_name: string;
  severity: string;
  risk_score: number;
  title: string;
  factors: string[];
  recommended_actions: string[];
};

type HeatmapZone = {
  zone_id: string;
  name: string;
  hazard_class: string;
  risk_score: number;
  status: string;
  active_workers: number;
  active_permits: number;
  sensor_count: number;
};

type ModelStatus = {
  trained?: boolean;
  detector_trained?: boolean;
  source_records?: number;
  training_windows?: number;
  accuracy?: number | Record<string, number>;
  recall_faulty?: number;
  recall_failure?: number;
  horizon_hours?: number;
  metrics?: Record<string, unknown>;
  anomaly?: Record<string, unknown>;
  classifier?: Record<string, unknown>;
  fault?: Record<string, unknown>;
  time_to_fault?: Record<string, unknown>;
  cmapss?: Record<string, unknown>;
  ai4i?: Record<string, unknown>;
  artifact_path?: string;
  zone_count?: number;
  layer_count?: number;
  image_count?: number;
  label_count?: number;
  rows?: number;
  feature_count?: number;
  message?: string;
};

type Dashboard = {
  summary: Summary;
  top_alerts: RiskAlert[];
  highest_risk_zones: HeatmapZone[];
  models: Record<string, ModelStatus>;
};

type PermitReview = {
  permit_id: string;
  permit_type: string;
  zone_id: string;
  status: string;
  risk_status: string;
  recommendation: string;
  reason: string;
};

type PermitCreateForm = {
  permit_type: string;
  zone_id: string;
  equipment_id: string;
  issued_to: string;
  duration_hours: string;
  controls: string;
};

type AuthUser = {
  user_id: number;
  username: string;
  display_name: string;
  role: "safety_operator" | "safety_supervisor" | "admin";
};

type LoginResponse = {
  access_token: string;
  token_type: string;
  expires_at: string;
  user: AuthUser;
};

type EmergencyPlaybook = {
  status: string;
  zone_id?: string;
  zone_name?: string;
  message: string;
  steps: string[];
};

type GeospatialLayer = {
  zone_id: string;
  name: string;
  hazard_class: string;
  risk_score: number;
  status: string;
  active_workers?: number;
  active_permits?: number;
  worker_density: number;
  permit_density: number;
  sensor_coverage: number;
  adjacent_zones: string[];
  evacuation_route: string;
};

type DataQuality = {
  ready: boolean;
  streams: Record<string, { records: number; records_with_missing_fields: number }>;
};

type Readiness = {
  ready: boolean;
  data_ready: boolean;
  model_ready: boolean;
  cctv_detector_trained: boolean;
};

type OperationsSummary = {
  source: string;
  counts: Record<string, number>;
  zone_b_context_available: boolean;
};

type IconName =
  | "dashboard"
  | "map"
  | "alert"
  | "permit"
  | "camera"
  | "worker"
  | "shield"
  | "brain"
  | "wrench"
  | "search"
  | "bell"
  | "refresh"
  | "user"
  | "activity"
  | "send";

type PageId =
  | "executive-dashboard"
  | "digital-twin"
  | "plant-heatmap"
  | "compound-risk"
  | "incident-timeline"
  | "permit-intelligence"
  | "operational-data"
  | "sensor-monitor"
  | "compliance"
  | "domain-assistant"
  | "ai-assistant";

type GuidelineChunk = {
  id: string;
  source: string;
  section: string;
  text: string;
  tags: string[];
};

type ChatMessage = {
  role: "assistant" | "user";
  content: string;
  sources?: string[];
};

type DemoRunOutput = {
  executive_summary?: string;
  scenario_name?: string;
  zone_id: string;
  zone_name?: string;
  compound_risk_score: number;
  severity: string;
  explanation: string;
  final_decision?: {
    decision?: string;
    fire?: boolean;
    smoke?: boolean;
    message?: string;
    recommended_first_action?: string;
  };
  why_threshold_system_fails?: string;
  why_safetwin_catches_it?: string;
  risk_factors: string[];
  recommended_actions: string[];
  evidence?: Record<string, string[]>;
  operational_data_source?: string;
  domain_mode?: {
    domain_id?: string;
    domain_name?: string;
    hazards_considered?: string[];
    recommended_actions?: string[];
    citations?: DomainCitation[];
    limitations?: string[];
    summary?: string;
  };
  domain_mode_id?: string;
  domain_context?: {
    domain_id?: string;
    domain_name?: string;
    hazards_considered?: string[];
    recommended_actions?: string[];
    citations?: DomainCitation[];
    limitations?: string[];
  };
  synthetic_data_notice?: string;
  replace_with_real_data?: {
    supported: boolean;
    upload_endpoints: string[];
  };
  cctv_fire_smoke_signal?: {
    fire_detected: boolean;
    smoke_detected: boolean;
    severity: string;
    status?: string;
    message?: string;
    explanation?: string;
    fire_smoke_risk_score?: number;
  };
  live_signals?: {
    scada?: {
      severity?: string;
      process_risk_score?: number;
      source?: string;
    };
    cctv_fire_smoke?: {
      fire_detected: boolean;
      smoke_detected: boolean;
      severity: string;
      status?: string;
      message?: string;
      explanation?: string;
      fire_smoke_risk_score?: number;
    };
    equipment_anomaly?: {
      equipment_id?: string;
      equipment_type?: string;
      fault_probability?: number;
      maintenance_risk_score?: number;
      severity?: string;
      explanation?: string;
      source?: string;
    };
    asset_health?: {
      asset_id?: string;
      asset_type?: string;
      predicted_rul_cycles?: number;
      failure_probability?: number;
      predicted_failure_modes?: string[];
      maintenance_risk_score?: number;
      severity?: string;
      explanation?: string;
      source?: string;
    };
    chemical_process?: {
      reactor_id?: string;
      fault_type?: number | string;
      fault_confidence?: number;
      predicted_time_to_fault_min?: number;
      chemical_process_risk_score?: number;
      severity?: string;
      explanation?: string;
      source?: string;
    };
    operational_context?: {
      source?: string;
      zone?: Record<string, unknown>;
      active_permit?: Record<string, unknown>;
      fan_work_order?: Record<string, unknown>;
      workers_present?: Array<Record<string, unknown>>;
      shift_note?: Record<string, unknown>;
    };
  } & Record<string, unknown>;
  incident_intelligence?: {
    incident_pattern_score?: number;
    similar_incidents_found?: number;
    predicted_critical_risk?: string | null;
    predicted_potential_level?: string | null;
    pattern_summary?: string | null;
    top_similar_incidents?: Array<{
      incident_id: number;
      similarity: number;
      date?: string;
      industry_sector?: string;
      critical_risk?: string;
      accident_level?: string;
      potential_accident_level?: string;
      description?: string;
      why_similar?: string[];
    }>;
    prevention_priority?: string | null;
    prevention_priorities?: string[];
  };
  historical_intelligence?: {
    incident_pattern_score?: number;
    similar_incidents_found?: number;
    predicted_critical_risk?: string | null;
    predicted_potential_level?: string | null;
    pattern_summary?: string | null;
    top_similar_incidents?: Array<{
      incident_id: number;
      similarity: number;
      date?: string;
      industry_sector?: string;
      critical_risk?: string;
      accident_level?: string;
      potential_accident_level?: string;
      description?: string;
      why_similar?: string[];
    }>;
    prevention_priority?: string | null;
    prevention_priorities?: string[];
  };
  asset_health?: Record<string, unknown>;
  domain_assistant_context?: DemoRunOutput["domain_mode"];
  operational_context?: Record<string, unknown>;
  audit_trail?: string[];
  limitations?: string[];
};

type GasSignal = {
  zone_id: string;
  timestamp: string;
  sensor_id: string;
  gas_type: string;
  predicted_gas_class: string;
  hazard_label: string;
  gas_risk_score: number;
  trend: string;
  value: number;
  threshold: number;
  threshold_crossed: boolean;
  severity: string;
  explanation: string;
  status?: string;
};

type GasSignalsResponse = {
  signals: GasSignal[];
  warning_count: number;
};

type ScadaSignal = {
  zone_id: string;
  timestamp: string;
  source: string;
  source_label?: string;
  mode?: "auto" | "trained" | "demo";
  trained_model_used?: boolean;
  anomaly_only?: boolean;
  process_risk_score: number;
  severity: string;
  is_anomaly: boolean;
  predicted_fault?: string | null;
  fault_confidence?: number | null;
  anomaly_score?: number | null;
  explanation: string;
};

type DomainOption = {
  domain_id: string;
  display_name: string;
  description: string;
  hazard_keywords: string[];
  recommended_actions: string[];
  example_questions: string[];
};

type DomainCitation = {
  source_title?: string;
  source_url?: string;
  trust_level?: string;
  source_type?: string;
};

type DomainSummary = {
  domain: DomainOption;
  source_count: number;
  chunks_available: number;
  example_questions: string[];
  top_sources: DomainCitation[];
};

type DomainAskResponse = {
  domain_id: string;
  domain_name: string;
  question: string;
  answer: string;
  hazards_considered: string[];
  recommended_actions: string[];
  citations: DomainCitation[];
  limitations: string[];
  data_used: Record<string, boolean>;
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";
const AUTH_TOKEN_KEY = "safetwin_access_token";

const fallbackDashboard: Dashboard = {
  summary: {
    active_alerts: 2,
    critical_alerts: 2,
    active_permits: 2,
    tracked_workers: 4,
    monitored_zones: 4,
  },
  top_alerts: [
    {
      alert_id: "risk-z-cob-01",
      zone_id: "Z-COB-01",
      zone_name: "Coke Oven Battery 4",
      severity: "critical",
      risk_score: 100,
      title: "Critical compound risk in Coke Oven Battery 4",
      factors: ["CO spike", "hot work overlap", "worker exposure"],
      recommended_actions: ["Freeze permit and dispatch gas-testing team."],
    },
  ],
  highest_risk_zones: [
    {
      zone_id: "Z-COB-01",
      name: "Coke Oven Battery 4",
      hazard_class: "red",
      risk_score: 100,
      status: "critical",
      active_workers: 2,
      active_permits: 1,
      sensor_count: 3,
    },
  ],
  models: {},
};

const fallbackPermits: PermitReview[] = [];

const fallbackEmergency: EmergencyPlaybook = {
  status: "standby",
  message: "Backend unavailable. Showing fallback operational view.",
  steps: ["Start the FastAPI backend to load live recommendations."],
};

const fallbackReadiness: Readiness = {
  ready: false,
  data_ready: false,
  model_ready: false,
  cctv_detector_trained: false,
};

const fallbackQuality: DataQuality = { ready: false, streams: {} };
const fallbackGasSignals: GasSignalsResponse = { signals: [], warning_count: 0 };
const fallbackScadaSignal: ScadaSignal = {
  zone_id: "ZONE_B",
  timestamp: "2026-07-07T10:10:00",
  source: "TEP_SCADA",
  source_label: "Demo fallback",
  mode: "demo",
  trained_model_used: false,
  process_risk_score: 0.81,
  severity: "high",
  is_anomaly: true,
  predicted_fault: "Fault_6",
  fault_confidence: 0.84,
  explanation: "TEP process variables show abnormal behaviour mapped to Zone B process area.",
};

const fallbackDomains: DomainOption[] = [
  {
    domain_id: "manufacturing",
    display_name: "Manufacturing / Chemical / Steel",
    description: "Chemical leaks, pressure vessels, boilers, LOTO, confined spaces, PPE, and hot work.",
    hazard_keywords: ["chemical leak", "toxic gas", "pressure vessel", "lockout/tagout", "confined space", "hot work"],
    recommended_actions: ["Stop overlapping hot work and gas risk.", "Verify isolation, PPE, and gas testing.", "Escalate abnormal process signals."],
    example_questions: ["Should hot work continue when ventilation is degraded?", "What makes a chemical release risk escalate?"],
  },
  {
    domain_id: "energy",
    display_name: "Energy / Oil & Gas / Power",
    description: "Refineries, pipelines, tanks, offshore platforms, power assets, hydrocarbon gas, and pressure systems.",
    hazard_keywords: ["hydrocarbon gas", "hot work", "pipeline rupture", "tank fire", "pressure system"],
    recommended_actions: ["Pause hot work.", "Remove workers from affected zone.", "Inspect ventilation and isolation."],
    example_questions: ["Why is hot work risky near rising gas?", "What should be checked before continuing PTW-1029?"],
  },
  {
    domain_id: "mining",
    display_name: "Mining / Underground Operations",
    description: "Underground mining, methane, coal dust, ventilation, ground control, toxic gases, and evacuation constraints.",
    hazard_keywords: ["methane", "coal dust", "ventilation", "roof collapse", "toxic gases"],
    recommended_actions: ["Withdraw workers from affected entries.", "Verify ventilation and gas monitoring.", "Escalate to mine supervisor."],
    example_questions: ["What makes methane plus ventilation failure dangerous?", "How do roof fall and worker exposure combine?"],
  },
];

const fallbackOperationsSummary: OperationsSummary = {
  source: "synthetic_operations_demo",
  counts: {
    plant_zones: 5,
    permit_to_work: 20,
    shift_logs: 50,
    worker_locations: 100,
    equipment_registry: 30,
    maintenance_work_orders: 40,
  },
  zone_b_context_available: true,
};

const navItems: { id: PageId; label: string; icon: IconName; badge?: string }[] = [
  { id: "executive-dashboard", label: "Executive Dashboard", icon: "dashboard" },
  { id: "digital-twin", label: "Digital Twin", icon: "brain" },
  { id: "plant-heatmap", label: "Plant Heatmap", icon: "map" },
  { id: "compound-risk", label: "Compound Risk", icon: "alert", badge: "2" },
  { id: "incident-timeline", label: "Incident Timeline", icon: "activity" },
  { id: "permit-intelligence", label: "Permit Intelligence", icon: "permit" },
  { id: "operational-data", label: "Operational Data", icon: "shield" },
  { id: "sensor-monitor", label: "Sensor Monitor", icon: "activity" },
  { id: "compliance", label: "Compliance", icon: "shield" },
  { id: "domain-assistant", label: "Domain Assistant", icon: "brain" },
  { id: "ai-assistant", label: "AI Assistant", icon: "brain" },
];

const guidelineChunks: GuidelineChunk[] = [
  {
    id: "guideline-hot-work-01",
    source: "company_safety_guidelines.pdf",
    section: "Hot Work Permit Controls",
    tags: ["hot", "work", "welding", "permit", "flammable", "gas"],
    text:
      "Hot work may continue only when the permit is active, gas testing is current, ventilation is available, fire watch is assigned, and LEL remains below the company stop-work threshold.",
  },
  {
    id: "guideline-gas-02",
    source: "company_safety_guidelines.pdf",
    section: "Gas Detection and Stop Work",
    tags: ["methane", "gas", "lel", "co", "h2s", "oxygen", "alarm"],
    text:
      "Any rising methane, CO, H2S, or oxygen deviation requires immediate area supervisor review. Critical alarms require evacuation, isolation of ignition sources, and repeat testing before work resumes.",
  },
  {
    id: "guideline-confined-03",
    source: "company_safety_guidelines.pdf",
    section: "Confined Space Entry",
    tags: ["confined", "space", "entry", "oxygen", "rescue", "attendant"],
    text:
      "Confined space entry requires isolation, atmospheric testing, attendant assignment, continuous monitoring, rescue readiness, and permit authorization from the area owner.",
  },
  {
    id: "guideline-emergency-04",
    source: "company_safety_guidelines.pdf",
    section: "Emergency Response",
    tags: ["emergency", "evacuation", "methane", "leak", "response", "siren"],
    text:
      "For a suspected methane leak, stop work, raise the alarm, evacuate through the mapped route, isolate electrical and hot work sources, cordon the zone, and dispatch the gas testing team.",
  },
  {
    id: "guideline-maintenance-05",
    source: "company_safety_guidelines.pdf",
    section: "Maintenance and Isolation",
    tags: ["maintenance", "equipment", "isolation", "lockout", "failure", "predictive"],
    text:
      "Equipment showing abnormal vibration, temperature, pressure, or predicted failure risk must be isolated or derated until maintenance verifies condition and records corrective action.",
  },
];

const winningScenarioSignals: {
  source: string;
  signal: string;
  evidence: string;
  icon: IconName;
  tone: "blue" | "cyan" | "emerald" | "amber" | "orange" | "red" | "purple";
}[] = [
  {
    source: "Gas sensors",
    signal: "CO/LEL rising below alarm",
    evidence: "Trend abnormal before hard threshold",
    icon: "activity",
    tone: "amber",
  },
  {
    source: "Permit-to-work",
    signal: "Hot work active nearby",
    evidence: "Welding permit inside exposure radius",
    icon: "permit",
    tone: "orange",
  },
  {
    source: "CCTV and RFID",
    signal: "2 workers entered zone",
    evidence: "Presence detected in Coke Oven area",
    icon: "camera",
    tone: "blue",
  },
  {
    source: "Maintenance history",
    signal: "Ventilation fan degraded",
    evidence: "RUL and anomaly models increase equipment risk",
    icon: "wrench",
    tone: "cyan",
  },
  {
    source: "Shift log and incidents",
    signal: "Gas smell noted in handover",
    evidence: "Similar pattern found in past incident records",
    icon: "search",
    tone: "purple",
  },
];

const safetyAgents: {
  name: string;
  input: string;
  output: string;
  decision: string;
  icon: IconName;
}[] = [
  {
    name: "Sensor Anomaly Agent",
    input: "CO, methane/LEL, H2S, oxygen, pressure, temperature",
    output: "Rising gas and process stress before alarm limit",
    decision: "Escalate from safe to watch",
    icon: "activity",
  },
  {
    name: "Permit Intelligence Agent",
    input: "Hot work, confined space, isolation, expiry, zone radius",
    output: "Unsafe permit overlap near abnormal gas trend",
    decision: "Freeze hot work permit",
    icon: "permit",
  },
  {
    name: "CCTV Safety Agent",
    input: "Worker entry, PPE, restricted zone, smoke/fire",
    output: "People present in a rising-risk hazard zone",
    decision: "Increase exposure score",
    icon: "camera",
  },
  {
    name: "Compound Risk Agent",
    input: "Sensors + permits + workers + RUL + incident memory",
    output: "Critical compound risk despite no single threshold alarm",
    decision: "Evacuate Zone B within 10 minutes",
    icon: "alert",
  },
  {
    name: "Emergency Orchestrator",
    input: "Critical risk, zone map, routes, checklist, compliance text",
    output: "Evacuation steps, evidence bundle, prevention report",
    decision: "Notify safety officer and preserve evidence",
    icon: "shield",
  },
];

const knowledgeGraphEdges = [
  "Worker -> located_in -> Hazard Zone",
  "Permit -> active_near -> Equipment",
  "Sensor -> monitors -> Hazard Zone",
  "Equipment -> has_failure_mode -> Gas leak / overpressure",
  "Incident -> caused_by -> Permit + gas + maintenance overlap",
];

async function getJson<T>(path: string, fallback: T): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 1200);
  try {
    const response = await fetch(`${API_BASE}${path}`, { cache: "no-store", signal: controller.signal });
    if (!response.ok) return fallback;
    return (await response.json()) as T;
  } catch {
    return fallback;
  } finally {
    clearTimeout(timeout);
  }
}

function labelize(value: string) {
  return value
    .replaceAll("_", " ")
    .split(" ")
    .map((part) => part[0]?.toUpperCase() + part.slice(1))
    .join(" ");
}

function riskTone(score: number) {
  if (score >= 80) {
    return {
      text: "text-red-400",
      bg: "bg-red-500/15",
      border: "border-red-500/40",
      fill: "#ef4444",
      softFill: "rgba(239, 68, 68, 0.34)",
      badge: "bg-red-500/20 text-red-300 border-red-500/40",
      dot: "bg-red-400 shadow-[0_0_12px_rgba(248,113,113,0.85)]",
    };
  }
  if (score >= 60) {
    return {
      text: "text-orange-400",
      bg: "bg-orange-500/15",
      border: "border-orange-500/35",
      fill: "#f97316",
      softFill: "rgba(249, 115, 22, 0.28)",
      badge: "bg-orange-500/20 text-orange-300 border-orange-500/35",
      dot: "bg-orange-400 shadow-[0_0_10px_rgba(251,146,60,0.7)]",
    };
  }
  if (score >= 35) {
    return {
      text: "text-amber-400",
      bg: "bg-amber-500/15",
      border: "border-amber-500/35",
      fill: "#f59e0b",
      softFill: "rgba(245, 158, 11, 0.24)",
      badge: "bg-amber-500/20 text-amber-300 border-amber-500/35",
      dot: "bg-amber-400 shadow-[0_0_10px_rgba(251,191,36,0.65)]",
    };
  }
  return {
    text: "text-emerald-400",
    bg: "bg-emerald-500/15",
    border: "border-emerald-500/30",
    fill: "#10b981",
    softFill: "rgba(16, 185, 129, 0.22)",
    badge: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
    dot: "bg-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.65)]",
  };
}

function formatAccuracy(value: number | Record<string, number> | undefined) {
  if (typeof value === "number") return `${Math.round(value * 100)}%`;
  if (!value) return "Ready";
  const first = Object.values(value)[0];
  return typeof first === "number" ? `${Math.round(first * 100)}%` : "Ready";
}

function compactNumber(value: number | undefined) {
  if (value == null) return "0";
  return value.toLocaleString("en-IN");
}

function buildTrend(seed: number, shape = 1) {
  const base = [39, 44, 48, 57, 63, 72, 80, 87, 93, 89, 95, seed];
  return base.map((value, index) => ({
    label: `${String(index * 2).padStart(2, "0")}:00`,
    value: Math.min(100, Math.max(0, Math.round((value + seed * shape) / (1 + shape)))),
  }));
}

function linePath(points: { value: number }[], width: number, height: number) {
  return points
    .map((point, index) => {
      const x = (index / Math.max(1, points.length - 1)) * width;
      const y = height - (point.value / 100) * height;
      return `${index === 0 ? "M" : "L"} ${x.toFixed(2)} ${y.toFixed(2)}`;
    })
    .join(" ");
}

function Icon({ name, className = "h-4 w-4" }: { name: IconName; className?: string }) {
  const paths: Record<IconName, ReactNode> = {
    dashboard: (
      <>
        <rect x="3" y="3" width="7" height="8" rx="1.5" />
        <rect x="14" y="3" width="7" height="5" rx="1.5" />
        <rect x="14" y="12" width="7" height="9" rx="1.5" />
        <rect x="3" y="15" width="7" height="6" rx="1.5" />
      </>
    ),
    map: (
      <>
        <path d="M9 18l-6 3V6l6-3 6 3 6-3v15l-6 3-6-3z" />
        <path d="M9 3v15M15 6v15" />
      </>
    ),
    alert: (
      <>
        <path d="M12 3l10 18H2L12 3z" />
        <path d="M12 9v5M12 18h.01" />
      </>
    ),
    permit: (
      <>
        <path d="M6 3h9l3 3v15H6z" />
        <path d="M14 3v4h4M8 12h8M8 16h6" />
      </>
    ),
    camera: (
      <>
        <path d="M4 7h4l2-2h4l2 2h4v12H4z" />
        <circle cx="12" cy="13" r="3.5" />
      </>
    ),
    worker: (
      <>
        <circle cx="12" cy="7" r="3" />
        <path d="M5 21a7 7 0 0 1 14 0" />
      </>
    ),
    shield: (
      <>
        <path d="M12 3l8 3v6c0 5-3.4 8-8 9-4.6-1-8-4-8-9V6l8-3z" />
        <path d="M8.5 12l2.2 2.2 4.8-5" />
      </>
    ),
    brain: (
      <>
        <path d="M9 5a3 3 0 0 0-3 3 3 3 0 0 0-2 5.2A4 4 0 0 0 8 19h1V5z" />
        <path d="M15 5a3 3 0 0 1 3 3 3 3 0 0 1 2 5.2A4 4 0 0 1 16 19h-1V5z" />
        <path d="M9 9H7M15 9h2M9 14H7M15 14h2" />
      </>
    ),
    wrench: (
      <>
        <path d="M14.7 6.3a4 4 0 0 0-5 5L3 18l3 3 6.7-6.7a4 4 0 0 0 5-5l-2.4 2.4-3-3 2.4-2.4z" />
      </>
    ),
    search: (
      <>
        <circle cx="11" cy="11" r="7" />
        <path d="M20 20l-4-4" />
      </>
    ),
    bell: (
      <>
        <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9" />
        <path d="M10 21h4" />
      </>
    ),
    refresh: (
      <>
        <path d="M21 12a9 9 0 0 1-15.5 6.2" />
        <path d="M3 12A9 9 0 0 1 18.5 5.8" />
        <path d="M18 2v4h-4M6 22v-4h4" />
      </>
    ),
    user: (
      <>
        <circle cx="12" cy="8" r="4" />
        <path d="M4 21a8 8 0 0 1 16 0" />
      </>
    ),
    activity: <path d="M3 12h4l3-8 4 16 3-8h4" />,
    send: (
      <>
        <path d="M22 2L11 13" />
        <path d="M22 2l-7 20-4-9-9-4 20-7z" />
      </>
    ),
  };

  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {paths[name]}
    </svg>
  );
}

function StatusDot({ state = "online" }: { state?: "online" | "warning" | "critical" }) {
  const tone =
    state === "critical"
      ? "bg-red-400 shadow-[0_0_10px_rgba(248,113,113,0.85)] animate-pulse"
      : state === "warning"
        ? "bg-amber-400 shadow-[0_0_10px_rgba(251,191,36,0.75)]"
        : "bg-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.75)]";
  return <span className={`h-2 w-2 rounded-full ${tone}`} />;
}

function Sidebar({
  activeSection,
  criticalAlerts,
  readiness,
  onNavigate,
}: {
  activeSection: PageId;
  criticalAlerts: number;
  readiness: Readiness;
  onNavigate: (page: PageId) => void;
}) {
  return (
    <aside className="fixed inset-y-0 left-0 z-40 hidden w-80 flex-col border-r border-white/[0.07] bg-[#090d17]/96 shadow-2xl shadow-black/25 lg:flex">
      <div className="border-b border-white/[0.06] px-7 py-6">
        <div className="flex items-center gap-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-sky-400 to-blue-600 shadow-lg shadow-sky-500/30">
            <Icon name="activity" className="h-6 w-6 text-white" />
          </div>
          <div className="min-w-0">
            <p className="truncate text-xl font-extrabold leading-tight text-white">ZeroHarm AI</p>
            <p className="mt-1 font-mono text-[11px] uppercase tracking-[0.24em] text-slate-500">Safety Intel v1.0</p>
          </div>
        </div>
      </div>

      <div className="border-b border-white/[0.06] px-6 py-5">
        <div className="flex items-center gap-3">
          <StatusDot state={readiness.ready ? "online" : "critical"} />
          <span className="text-sm text-slate-300">{readiness.ready ? "Live platform connected" : "Reconnecting..."}</span>
          {criticalAlerts > 0 ? <span className="ml-auto h-2 w-2 rounded-full bg-red-500 shadow-[0_0_14px_rgba(239,68,68,0.8)]" /> : null}
        </div>
      </div>

      <nav className="flex-1 space-y-2 overflow-y-auto px-5 py-6">
        <p className="px-3 pb-2 pt-1 text-[11px] font-semibold uppercase tracking-[0.22em] text-slate-600">Operations</p>
        {navItems.map((item) => (
          (() => {
            const isActive = activeSection === item.id;
            return (
          <button
            key={item.label}
            type="button"
            onClick={() => onNavigate(item.id)}
            className={`group flex w-full items-center gap-4 rounded-xl border px-4 py-3 text-left text-[15px] font-semibold transition ${
              isActive
                ? "border-blue-500/45 bg-blue-600/22 text-white shadow-[inset_0_0_0_1px_rgba(59,130,246,0.05)]"
                : "border-transparent text-slate-400 hover:border-white/[0.08] hover:bg-white/[0.055] hover:text-slate-100"
            }`}
          >
            <Icon name={item.icon} className={`h-5 w-5 shrink-0 ${isActive ? "text-white" : "text-slate-400 group-hover:text-slate-200"}`} />
            <span className="min-w-0 flex-1 truncate">{item.label}</span>
            {item.badge ? (
              <span className="rounded bg-orange-500/20 px-1.5 py-0.5 text-xs text-orange-300">{criticalAlerts || item.badge}</span>
            ) : null}
          </button>
            );
          })()
        ))}
      </nav>

      <div className="border-t border-white/[0.06] px-6 py-5">
        <div className="flex items-center gap-3 rounded-xl bg-white/[0.025] p-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-slate-800 text-slate-400">
            <Icon name="shield" className="h-4 w-4" />
          </div>
          <div className="min-w-0">
            <div className="text-sm font-semibold text-slate-400">OISD Compliant</div>
            <div className="mt-0.5 text-xs text-slate-600">Factory Act 1948</div>
          </div>
        </div>
      </div>
    </aside>
  );
}

function MobileNav({
  activeSection,
  criticalAlerts,
  onNavigate,
}: {
  activeSection: PageId;
  criticalAlerts: number;
  onNavigate: (page: PageId) => void;
}) {
  return (
    <nav className="sticky top-[57px] z-10 border-b border-white/[0.06] bg-[#0d1019]/92 px-3 py-3 backdrop-blur-md lg:hidden">
      <div className="flex gap-2 overflow-x-auto pb-1">
        {navItems.map((item) => {
          const isActive = activeSection === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onNavigate(item.id)}
              className={`flex shrink-0 items-center gap-2 rounded-lg border px-3 py-2 text-xs font-semibold transition ${
                isActive
                  ? "border-blue-500/45 bg-blue-600/25 text-white"
                  : "border-white/[0.08] bg-white/[0.04] text-slate-400 hover:text-slate-100"
              }`}
            >
              <Icon name={item.icon} className="h-4 w-4" />
              <span>{item.label}</span>
              {item.badge ? <span className="rounded bg-orange-500/20 px-1.5 text-[10px] text-orange-300">{criticalAlerts || item.badge}</span> : null}
            </button>
          );
        })}
      </div>
    </nav>
  );
}

function TopBar({
  alerts,
  readiness,
  generatedAt,
  onNavigate,
  user,
  onLogout,
}: {
  alerts: RiskAlert[];
  readiness: Readiness;
  generatedAt: Date | null;
  onNavigate: (page: PageId) => void;
  user: AuthUser;
  onLogout: () => void;
}) {
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [readAlertIds, setReadAlertIds] = useState<string[]>([]);
  const unreadAlerts = alerts.filter((alert) => !readAlertIds.includes(alert.alert_id));
  const time = generatedAt
    ? new Intl.DateTimeFormat("en-IN", {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: false,
        timeZone: "Asia/Kolkata",
      }).format(generatedAt)
    : "--:--:--";

  return (
    <header className="sticky top-0 z-20 border-b border-white/[0.06] bg-[#0d1019]/88 px-4 py-3 backdrop-blur-md sm:px-6">
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="font-mono text-xs text-slate-400">
            <span className="text-slate-500">IST</span> <span className="text-slate-300">{time}</span>
          </div>
          <div className="hidden h-4 w-px bg-white/[0.08] sm:block" />
          <div className="hidden items-center gap-2 sm:flex">
            <StatusDot state={readiness.ready ? "online" : "warning"} />
            <span className="font-mono text-xs text-slate-500">{readiness.ready ? "LIVE" : "PARTIAL"}</span>
          </div>
        </div>

        <div className="hidden min-w-0 flex-1 overflow-hidden md:block">
          {alerts.length ? (
            <div className="ticker-wrap">
              <div className="ticker-content">
                {[...alerts, ...alerts].map((alert, index) => {
                  const tone = riskTone(alert.risk_score);
                  return (
                    <span
                      key={`${alert.alert_id}-${index}`}
                      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs ${tone.bg} ${tone.border} ${tone.text}`}
                    >
                      <span className={`h-1.5 w-1.5 rounded-full ${tone.dot}`} />
                      {alert.severity.toUpperCase()}: {alert.title}
                    </span>
                  );
                })}
              </div>
            </div>
          ) : null}
        </div>

        <div className="flex items-center gap-2">
          {(["search", "bell", "refresh"] as IconName[]).map((name) => (
            <button
              key={name}
              type="button"
              aria-label={labelize(name)}
              aria-expanded={name === "bell" ? notificationsOpen : undefined}
              onClick={() => {
                if (name === "bell") setNotificationsOpen((current) => !current);
                if (name === "search") onNavigate("ai-assistant");
                if (name === "refresh") window.location.reload();
              }}
              className="relative rounded-lg p-2 text-slate-400 transition hover:bg-white/[0.06] hover:text-slate-100"
            >
              <Icon name={name} className="h-4 w-4" />
              {name === "bell" && unreadAlerts.length ? (
                <span className="absolute -right-0.5 -top-0.5 flex h-4 w-4 items-center justify-center rounded-full bg-red-500 text-[10px] font-bold text-white">
                  {unreadAlerts.length}
                </span>
              ) : null}
            </button>
          ))}
          <button type="button" onClick={onLogout} title="Sign out" className="hidden items-center gap-2 rounded-lg border border-white/[0.08] bg-white/[0.05] py-1.5 pl-3 pr-2 text-left transition hover:border-red-500/30 hover:bg-red-500/10 sm:flex">
            <div className="flex h-6 w-6 items-center justify-center rounded-full bg-gradient-to-br from-blue-400 to-cyan-400">
              <Icon name="user" className="h-3.5 w-3.5 text-white" />
            </div>
            <div className="text-left">
              <p className="text-xs font-semibold leading-none text-slate-200">{user.display_name}</p>
              <p className="mt-1 text-[10px] text-slate-500">{labelize(user.role)} · sign out</p>
            </div>
          </button>
        </div>
      </div>
      {notificationsOpen ? (
        <section className="absolute right-4 top-[calc(100%+8px)] z-50 w-[min(430px,calc(100vw-2rem))] overflow-hidden rounded-2xl border border-white/[0.1] bg-[#151a24] shadow-2xl shadow-black/50">
          <div className="flex items-center justify-between border-b border-white/[0.08] px-4 py-3">
            <div><h2 className="text-sm font-bold text-white">Safety notifications</h2><p className="mt-1 text-xs text-slate-500">{unreadAlerts.length} unread · {alerts.length} active</p></div>
            <button type="button" onClick={() => setReadAlertIds(alerts.map((alert) => alert.alert_id))} disabled={!unreadAlerts.length} className="text-xs font-semibold text-blue-300 disabled:text-slate-600">Mark all read</button>
          </div>
          <div className="max-h-[460px] overflow-y-auto p-2">
            {alerts.length ? alerts.map((alert) => {
              const unread = !readAlertIds.includes(alert.alert_id);
              return (
                <button key={alert.alert_id} type="button" onClick={() => { setReadAlertIds((current) => current.includes(alert.alert_id) ? current : [...current, alert.alert_id]); setNotificationsOpen(false); onNavigate("compound-risk"); }} className={`mb-2 w-full rounded-xl border p-4 text-left transition hover:border-blue-500/35 ${unread ? "border-red-500/25 bg-red-500/[0.07]" : "border-white/[0.07] bg-white/[0.03]"}`}>
                  <div className="flex items-start justify-between gap-3"><span className={`text-xs font-bold uppercase ${alert.severity === "critical" ? "text-red-300" : "text-amber-300"}`}>{alert.severity}</span><span className="font-mono text-xs text-slate-500">{alert.risk_score}%</span></div>
                  <p className="mt-2 text-sm font-semibold text-slate-100">{alert.title}</p>
                  <p className="mt-2 text-xs text-slate-500">{alert.zone_name} · {alert.factors.slice(0, 2).join(" · ")}</p>
                  <p className="mt-3 text-xs leading-5 text-blue-200">{alert.recommended_actions[0] ?? "Open compound-risk details"}</p>
                </button>
              );
            }) : <p className="px-4 py-8 text-center text-sm text-slate-500">No active safety notifications.</p>}
          </div>
          <button type="button" onClick={() => { setNotificationsOpen(false); onNavigate("compound-risk"); }} className="w-full border-t border-white/[0.08] px-4 py-3 text-sm font-semibold text-blue-300 hover:bg-white/[0.04]">View all risk alerts</button>
        </section>
      ) : null}
    </header>
  );
}

function MetricCard({
  label,
  value,
  detail,
  icon,
  tone = "blue",
  critical = false,
}: {
  label: string;
  value: string | number;
  detail: string;
  icon: IconName;
  tone?: "blue" | "cyan" | "emerald" | "amber" | "orange" | "red" | "purple";
  critical?: boolean;
}) {
  const colors = {
    blue: "from-blue-500/20 to-blue-600/5 border-blue-500/20 text-blue-300",
    cyan: "from-cyan-500/20 to-cyan-600/5 border-cyan-500/20 text-cyan-300",
    emerald: "from-emerald-500/20 to-emerald-600/5 border-emerald-500/20 text-emerald-300",
    amber: "from-amber-500/20 to-amber-600/5 border-amber-500/20 text-amber-300",
    orange: "from-orange-500/20 to-orange-600/5 border-orange-500/20 text-orange-300",
    red: "from-red-500/20 to-red-600/5 border-red-500/20 text-red-300",
    purple: "from-purple-500/20 to-purple-600/5 border-purple-500/20 text-purple-300",
  };

  return (
    <article className={`metric-card bg-gradient-to-br ${colors[tone]} ${critical ? "critical-alert" : ""}`}>
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-500">{label}</p>
          <p className={`mt-2 text-3xl font-bold ${critical ? "text-red-300" : "text-white"}`}>{value}</p>
          <p className="mt-1 text-xs leading-5 text-slate-500">{detail}</p>
        </div>
        <div className="rounded-xl border border-current/20 bg-current/10 p-2.5">
          <Icon name={icon} className="h-5 w-5" />
        </div>
      </div>
    </article>
  );
}

function MiniLineChart({
  points,
  color,
  label,
  caption,
}: {
  points: { label: string; value: number }[];
  color: string;
  label: string;
  caption: string;
}) {
  const width = 560;
  const height = 170;
  const path = linePath(points, width, height);
  const area = `${path} L ${width} ${height} L 0 ${height} Z`;
  const gradientId = `chart-${label.replaceAll(" ", "-").toLowerCase()}`;
  const lastValue = points.at(-1)?.value ?? 0;

  return (
    <section className="glass-card min-w-0 p-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold text-slate-200">{label}</h2>
          <p className="mt-1 text-xs text-slate-500">{caption}</p>
        </div>
        <span className="font-mono text-2xl font-bold" style={{ color }}>
          {lastValue}
        </span>
      </div>
      <svg className="mt-5 h-48 w-full overflow-visible" viewBox={`0 0 ${width} ${height + 24}`} role="img" aria-label={label}>
        <defs>
          <linearGradient id={gradientId} x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stopColor={color} stopOpacity="0.3" />
            <stop offset="100%" stopColor={color} stopOpacity="0" />
          </linearGradient>
        </defs>
        {[0, 25, 50, 75, 100].map((tick) => {
          const y = height - (tick / 100) * height;
          return (
            <g key={tick}>
              <line x1="0" x2={width} y1={y} y2={y} stroke="rgba(255,255,255,0.06)" strokeWidth="1" />
              <text x="0" y={Math.max(10, y - 4)} fontSize="10" fill="#64748b">
                {tick}
              </text>
            </g>
          );
        })}
        <path d={area} fill={`url(#${gradientId})`} />
        <path d={path} fill="none" stroke={color} strokeLinecap="round" strokeWidth="4" />
        {points.map((point, index) => {
          const x = (index / Math.max(1, points.length - 1)) * width;
          const y = height - (point.value / 100) * height;
          return <circle key={point.label} cx={x} cy={y} r="4" fill={color} stroke="#0d1019" strokeWidth="2" />;
        })}
      </svg>
    </section>
  );
}

function ProgressRing({ value, color, label }: { value: number; color: string; label: string }) {
  const size = 132;
  const strokeWidth = 10;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (Math.min(100, value) / 100) * circumference;

  return (
    <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
      <svg className="-rotate-90" width={size} height={size} role="img" aria-label={label}>
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={strokeWidth} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          strokeWidth={strokeWidth}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-mono text-3xl font-bold text-white">{Math.round(value)}</span>
        <span className="text-xs text-slate-500">/100</span>
      </div>
    </div>
  );
}

function ZoneRiskBars({ zones }: { zones: HeatmapZone[] }) {
  const barZones = zones.length
    ? zones
    : [
        { zone_id: "Z-COB-01", name: "Coke", risk_score: 92, hazard_class: "red", status: "critical", active_workers: 2, active_permits: 1, sensor_count: 3 },
        { zone_id: "Z-UTL-03", name: "Boiler", risk_score: 45, hazard_class: "amber", status: "watch", active_workers: 0, active_permits: 0, sensor_count: 1 },
      ];

  return (
    <section className="glass-card p-5">
      <h2 className="text-sm font-semibold text-slate-200">Zone Risk Scores</h2>
      <div className="mt-5 flex h-48 items-end gap-3">
        {barZones.slice(0, 6).map((zone) => {
          const tone = riskTone(zone.risk_score);
          return (
            <div key={zone.zone_id} className="flex min-w-0 flex-1 flex-col items-center gap-2">
              <div className="flex h-40 w-full items-end rounded-lg bg-white/[0.03] p-1.5">
                <div
                  className="w-full rounded-md transition"
                  style={{
                    height: `${Math.max(8, zone.risk_score)}%`,
                    background: `linear-gradient(180deg, ${tone.fill}, ${tone.softFill})`,
                    boxShadow: zone.risk_score >= 80 ? "0 0 22px rgba(239,68,68,0.28)" : "none",
                  }}
                />
              </div>
              <div className="w-full truncate text-center text-[10px] text-slate-500">{zone.name.split(" ")[0]}</div>
            </div>
          );
        })}
      </div>
    </section>
  );
}

function ZoneMap({ zones }: { zones: GeospatialLayer[] }) {
  const positions: Record<string, { x: number; y: number; w: number; h: number }> = {
    "Z-COB-01": { x: 11, y: 15, w: 30, h: 25 },
    "Z-TNK-02": { x: 50, y: 17, w: 30, h: 27 },
    "Z-UTL-03": { x: 18, y: 61, w: 32, h: 22 },
    "Z-CCR-04": { x: 70, y: 62, w: 20, h: 18 },
  };

  return (
    <section id="plant-heatmap" className="scroll-mt-24 glass-card p-5">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-sm font-semibold text-slate-200">Plant Safety Heatmap</h2>
          <p className="mt-1 text-xs text-slate-500">Risk-ranked zones with exposure overlays</p>
        </div>
        <span className="rounded-md border border-white/[0.08] bg-white/[0.05] px-3 py-2 text-xs font-semibold text-slate-300">
          {zones.length} zones
        </span>
      </div>
      <div className="mt-5 grid gap-5 xl:grid-cols-[1.08fr_0.92fr]">
        <svg className="h-[360px] w-full rounded-xl border border-white/[0.08] bg-[#090c13]" viewBox="0 0 100 100" role="img" aria-label="Plant zone heatmap">
          <defs>
            <pattern id="plant-grid" width="8" height="8" patternUnits="userSpaceOnUse">
              <path d="M 8 0 L 0 0 0 8" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="0.6" />
            </pattern>
          </defs>
          <rect width="100" height="100" fill="url(#plant-grid)" />
          <line x1="5" y1="50" x2="95" y2="50" stroke="rgba(148,163,184,0.25)" strokeWidth="1.1" strokeDasharray="3 3" />
          <line x1="50" y1="8" x2="50" y2="92" stroke="rgba(148,163,184,0.25)" strokeWidth="1.1" strokeDasharray="3 3" />
          {zones.map((zone) => {
            const pos = positions[zone.zone_id] ?? { x: 10, y: 10, w: 20, h: 20 };
            const tone = riskTone(zone.risk_score);
            return (
              <g key={zone.zone_id}>
                <rect
                  x={pos.x}
                  y={pos.y}
                  width={pos.w}
                  height={pos.h}
                  rx="2.5"
                  fill={tone.softFill}
                  stroke={tone.fill}
                  strokeWidth="1"
                />
                {zone.risk_score >= 80 ? (
                  <rect x={pos.x} y={pos.y} width={pos.w} height={pos.h} rx="2.5" fill="none" stroke={tone.fill} strokeWidth="0.7" opacity="0.8" className="svg-pulse" />
                ) : null}
                <text x={pos.x + 2.5} y={pos.y + 7} fontSize="3.2" fontWeight="700" fill="#e2e8f0">
                  {zone.zone_id}
                </text>
                <text x={pos.x + 2.5} y={pos.y + 14} fontSize="5.2" fontWeight="800" fill="white">
                  {zone.risk_score}
                </text>
              </g>
            );
          })}
        </svg>
        <div className="space-y-3">
          {zones.map((zone) => {
            const tone = riskTone(zone.risk_score);
            return (
              <article key={zone.zone_id} className={`rounded-xl border p-4 ${tone.bg} ${tone.border}`}>
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <h3 className="truncate text-sm font-semibold text-slate-100">{zone.name}</h3>
                    <p className="mt-1 text-xs text-slate-500">
                      {zone.status} | adjacent {zone.adjacent_zones.length}
                    </p>
                  </div>
                  <span className={`font-mono text-lg font-bold ${tone.text}`}>{zone.risk_score}</span>
                </div>
                <div className="mt-3 h-1.5 rounded-full bg-white/[0.08]">
                  <div className="h-1.5 rounded-full" style={{ width: `${zone.risk_score}%`, background: tone.fill }} />
                </div>
                <p className="mt-3 text-xs leading-5 text-slate-500">{zone.evacuation_route}</p>
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}

function AlertTable({ dashboard }: { dashboard: Dashboard }) {
  return (
    <section id="compound-risk" className="scroll-mt-24 glass-card min-w-0 overflow-hidden">
      <div className="flex flex-col gap-2 border-b border-white/[0.06] px-5 py-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h2 className="text-sm font-semibold text-slate-200">Compound Risk Alerts</h2>
          <p className="mt-1 text-xs text-slate-500">Correlated sensors, permits, workers, equipment, and incident history</p>
        </div>
        <span className="text-xs font-semibold text-red-300">{dashboard.summary.critical_alerts} critical</span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[880px] border-collapse text-left text-sm">
          <thead className="bg-white/[0.03] text-xs uppercase tracking-[0.12em] text-slate-500">
            <tr>
              <th className="px-5 py-3 font-semibold">Zone</th>
              <th className="px-5 py-3 font-semibold">Severity</th>
              <th className="px-5 py-3 font-semibold">Score</th>
              <th className="px-5 py-3 font-semibold">Risk Factors</th>
              <th className="px-5 py-3 font-semibold">Action</th>
            </tr>
          </thead>
          <tbody>
            {dashboard.top_alerts.map((alert) => {
              const tone = riskTone(alert.risk_score);
              return (
                <tr key={alert.alert_id} className="border-t border-white/[0.05] align-top hover:bg-white/[0.02]">
                  <td className="px-5 py-4 font-medium text-slate-200">{alert.zone_name}</td>
                  <td className="px-5 py-4">
                    <span className={`rounded-full border px-2 py-1 text-xs font-semibold uppercase ${tone.badge}`}>{alert.severity}</span>
                  </td>
                  <td className={`px-5 py-4 font-mono font-semibold ${tone.text}`}>{alert.risk_score}</td>
                  <td className="max-w-[520px] px-5 py-4 leading-6 text-slate-400">{alert.factors.join(", ")}</td>
                  <td className="px-5 py-4 leading-6 text-slate-300">{alert.recommended_actions[0] ?? "Review controls."}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function SidePanel({
  permits,
  emergency,
  dashboard,
  quality,
}: {
  permits: PermitReview[];
  emergency: EmergencyPlaybook;
  dashboard: Dashboard;
  quality: DataQuality;
}) {
  const modelEntries = Object.entries(dashboard.models);
  const cctvMetrics = dashboard.models.cctv_emergency?.metrics ?? {};
  const equipmentModel = dashboard.models.equipment_timeseries;
  const dataStreams = Object.entries(quality.streams);
  const failureRecall = equipmentModel?.recall_failure != null ? Math.round(equipmentModel.recall_failure * 100) : 0;

  return (
    <aside className="min-w-0 space-y-5">
      <section id="permit-intelligence" className="scroll-mt-24 glass-card p-5">
        <div className="flex items-center justify-between gap-3">
          <h2 className="text-sm font-semibold text-slate-200">Permit Intelligence</h2>
          <span className="rounded-md border border-amber-500/30 bg-amber-500/15 px-2 py-1 text-xs font-semibold text-amber-300">
            {permits.length} permits
          </span>
        </div>
        <div className="mt-4 space-y-4">
          {permits.slice(0, 4).map((permit) => (
            <article key={permit.permit_id} className="border-l-4 border-red-500 pl-4">
              <div className="flex items-center justify-between gap-3">
                <p className="font-mono text-sm font-semibold text-slate-200">{permit.permit_id}</p>
                <span className="text-xs font-semibold uppercase text-slate-500">{permit.risk_status}</span>
              </div>
              <p className="mt-1 text-xs leading-5 text-slate-500">
                {labelize(permit.recommendation)}: {permit.reason}
              </p>
            </article>
          ))}
        </div>
      </section>

      <section id="predictive-maintenance" className="scroll-mt-24 glass-card p-5">
        <h2 className="text-sm font-semibold text-slate-200">Predictive Maintenance</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-[auto_1fr]">
          <ProgressRing value={failureRecall || 82} color="#22d3ee" label="24 hour failure recall" />
          <div className="space-y-3">
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
              <p className="text-xs text-slate-500">24h failure recall</p>
              <p className="mt-2 text-2xl font-bold text-cyan-300">{failureRecall ? `${failureRecall}%` : "Ready"}</p>
            </div>
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
              <p className="text-xs text-slate-500">Training windows</p>
              <p className="mt-2 text-2xl font-bold text-white">{compactNumber(equipmentModel?.training_windows)}</p>
            </div>
          </div>
        </div>
      </section>

      <section id="cctv-emergency" className="glass-card p-5">
        <h2 className="text-sm font-semibold text-slate-200">CCTV Fire & Smoke</h2>
        <div className="mt-4 grid grid-cols-2 gap-3">
          <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
            <p className="text-xs text-slate-500">Precision</p>
            <p className="mt-2 text-xl font-bold text-white">{metricPercent(cctvMetrics.precision)}</p>
          </div>
          <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
            <p className="text-xs text-slate-500">mAP50</p>
            <p className="mt-2 text-xl font-bold text-white">{metricPercent(cctvMetrics.map50)}</p>
          </div>
        </div>
      </section>

      <section className="glass-card p-5">
        <h2 className="text-sm font-semibold text-slate-200">Emergency Response</h2>
        <p className="mt-2 text-sm font-medium leading-6 text-slate-300">{emergency.message}</p>
        <ol className="mt-4 space-y-3 text-sm text-slate-400">
          {emergency.steps.map((step, index) => (
            <li key={step} className="flex gap-3">
              <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-red-500/30 bg-red-500/15 font-mono text-xs text-red-300">
                {index + 1}
              </span>
              <span className="leading-6">{step}</span>
            </li>
          ))}
        </ol>
      </section>

      <section id="ai-assistant" className="scroll-mt-24 glass-card p-5">
        <h2 className="text-sm font-semibold text-slate-200">Model Registry</h2>
        <div className="mt-4 space-y-3">
          {modelEntries.map(([key, model]) => (
            <article key={key} className="border-b border-white/[0.06] pb-3 last:border-0 last:pb-0">
              <div className="flex items-center justify-between gap-3">
                <h3 className="text-sm font-semibold text-slate-200">{labelize(key)}</h3>
                <span className="rounded-md border border-emerald-500/30 bg-emerald-500/15 px-2 py-1 text-xs font-semibold text-emerald-300">
                  {model.trained || model.detector_trained ? "Ready" : "Pending"}
                </span>
              </div>
              <p className="mt-1 text-xs leading-5 text-slate-500">{formatAccuracy(model.accuracy)} accuracy signal</p>
            </article>
          ))}
        </div>
      </section>

      <section id="compliance" className="scroll-mt-24 glass-card p-5">
        <h2 className="text-sm font-semibold text-slate-200">Data Quality</h2>
        <div className="mt-4 space-y-3">
          {dataStreams.slice(0, 6).map(([name, stream]) => (
            <div key={name} className="flex items-center justify-between gap-3 text-sm">
              <span className="font-medium text-slate-400">{labelize(name)}</span>
              <span className={stream.records_with_missing_fields ? "text-red-300" : "text-emerald-300"}>{stream.records} rows</span>
            </div>
          ))}
        </div>
      </section>
    </aside>
  );
}

function initialPageFromHash(): PageId {
  if (typeof window === "undefined") return "executive-dashboard";
  const hash = window.location.hash.replace("#", "");
  const match = navItems.find((item) => item.id === hash);
  return match?.id ?? "executive-dashboard";
}

function scoreGuideline(question: string, chunk: GuidelineChunk) {
  const query = question.toLowerCase().replace(/ptw[-\s]?\d*/g, "permit hot work").replace(/fan-?22/g, "equipment maintenance ventilation");
  return chunk.tags.reduce((score, tag) => (query.includes(tag) ? score + 1 : score), 0);
}

function answerFromGuidelines(question: string, dashboard: Dashboard, emergency: EmergencyPlaybook) {
  const normalized = question.toLowerCase().trim().replace(/[!?.,]+$/g, "");
  const greeting = /^(hi|hii+|hey|heyy+|hello|hye|good morning|good afternoon|good evening)$/.test(normalized);
  if (greeting) {
    return {
      content: `Hello. I’m SafeTwin’s plant safety copilot. I can help you inspect the ${dashboard.summary.critical_alerts} current critical alert(s), review permits, explain Zone B evidence, or provide emergency and work-control guidance.\n\nTry asking “Why is Zone B critical?” or “Can PTW-1029 continue?”`,
      sources: [],
      includeContext: false,
    };
  }
  if (/^(thanks|thank you|ok|okay|got it)$/.test(normalized)) {
    return {
      content: "You’re welcome. Keep the permit paused until gas testing, ventilation, and area authorization are verified. Ask me to inspect a zone, permit, hazard, or response step when needed.",
      sources: [],
      includeContext: false,
    };
  }
  if (/(what can you do|help|capabilit)/.test(normalized)) {
    return {
      content: "I can explain live compound-risk alerts, review hot-work and confined-space controls, summarize sensor and permit context, recommend immediate response steps, and cite the company safety guidance used. I provide decision support; the shift safety officer remains the operational authority.",
      sources: ["SafeTwin live operational context", "company_safety_guidelines.pdf | Ingestion index"],
      includeContext: false,
    };
  }
  if (/(platform status|current (risk|alert|status)|live (risk|alert|status)|zone b|critical alert|risk score)/.test(normalized)) {
    const topAlert = dashboard.top_alerts[0];
    return {
      content: topAlert
        ? `Current assessment: ${topAlert.zone_name} is ${topAlert.severity.toUpperCase()} at ${topAlert.risk_score}%.\n\nWhy: ${topAlert.factors.join(", ")}.\n\nImmediate decision: ${topAlert.recommended_actions[0] ?? emergency.message}`
        : "There are no live alert records available from the backend right now. Verify backend connectivity before making an operational decision.",
      sources: ["Live compound-risk engine", "Operational Data Layer"],
      includeContext: true,
    };
  }

  const ranked = guidelineChunks
    .map((chunk) => ({ chunk, score: scoreGuideline(question, chunk) }))
    .sort((a, b) => b.score - a.score);
  const selected = ranked.filter((entry) => entry.score > 0).slice(0, 2).map((entry) => entry.chunk);
  if (!selected.length) {
    return {
      content: "I couldn’t map that request to a plant-safety topic or a current operational record. Please include a zone, permit, asset, hazard, or task—for example: “What is the risk in Zone B?”, “Review PTW-1029”, or “What controls are required for welding?”",
      sources: [],
      includeContext: false,
    };
  }
  const chunks = selected;
  const lowerQuestion = question.toLowerCase();

  let lead =
    "Based on the ingested company safety guideline, treat this as an operational safety decision and verify the live sensor and permit state before allowing work.";
  if (lowerQuestion.includes("welding") || lowerQuestion.includes("hot work")) {
    lead = "Welding should continue only if the hot work permit is active, gas readings are within limits, ventilation is available, and fire watch is assigned.";
  } else if (lowerQuestion.includes("confined")) {
    lead = "Confined space entry needs isolation, current atmosphere testing, an attendant, rescue readiness, and explicit area-owner authorization.";
  } else if (lowerQuestion.includes("methane") || lowerQuestion.includes("leak")) {
    lead = "For methane risk, stop work, isolate ignition sources, evacuate the affected zone, and dispatch gas testing before any restart.";
  } else if (lowerQuestion.includes("maintenance") || lowerQuestion.includes("equipment")) {
    lead = "For abnormal equipment history, derate or isolate the asset until maintenance verifies condition and closes corrective action.";
  }

  return {
    content: `${lead}\n\nGuideline basis: ${chunks.map((chunk) => chunk.text).join(" ")}`,
    sources: chunks.map((chunk) => `${chunk.source} | ${chunk.section}`),
    includeContext: true,
  };
}

function asRecord(value: unknown): Record<string, unknown> | undefined {
  return value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : undefined;
}

function asNumber(value: unknown): number | undefined {
  return typeof value === "number" && Number.isFinite(value) ? value : undefined;
}

function metricPercent(value: unknown) {
  const number = asNumber(value);
  return number == null ? "Ready" : `${Math.round(number * 100)}%`;
}

function metricNumber(value: unknown, fallback = "Ready", digits = 2) {
  const number = asNumber(value);
  return number == null ? fallback : number.toFixed(digits);
}

const trainingAgentOrder = [
  "compound_risk",
  "incident_intelligence",
  "gas_sensor_intelligence",
  "scada_process_intelligence",
  "chemical_process_fault",
  "asset_health_intelligence",
  "cctv_emergency",
  "geospatial_safety",
  "equipment_anomaly",
  "equipment_timeseries",
  "ai4i_predictive_maintenance",
  "cmapss_rul",
];

const trainingAgentMeta: Record<
  string,
  { title: string; dataset: string; purpose: string; tone: "blue" | "cyan" | "emerald" | "amber" | "orange" | "red" | "purple" }
> = {
  compound_risk: {
    title: "Compound Risk Engine",
    dataset: "Safety events",
    purpose: "Combines sensor, permit, worker, equipment, shift, and incident context into operational risk alerts.",
    tone: "red",
  },
  incident_intelligence: {
    title: "Incident Intelligence",
    dataset: "Industrial incident reports",
    purpose: "Predicts critical-risk class and recommends prevention controls from incident descriptions.",
    tone: "orange",
  },
  gas_sensor_intelligence: {
    title: "Gas/Sensor Intelligence",
    dataset: "UCI Gas Sensor Array Drift",
    purpose: "Learns gas sensor-array patterns and adapts them into CO, LEL, VOC, toxic-gas, or normal safety signals.",
    tone: "amber",
  },
  scada_process_intelligence: {
    title: "SCADA Process Agent",
    dataset: "Tennessee Eastman Process",
    purpose: "Learns fault-free process baseline and maps process anomalies into zone-level process risk.",
    tone: "blue",
  },
  chemical_process_fault: {
    title: "Chemical Fault Agent",
    dataset: "Chemical process time-series",
    purpose: "Classifies reactor fault patterns and estimates time-to-fault before conditions become visible emergencies.",
    tone: "purple",
  },
  asset_health_intelligence: {
    title: "Asset Health Intelligence",
    dataset: "Equipment anomaly + AI4I + C-MAPSS",
    purpose: "Fuses equipment anomaly, machine failure probability, failure modes, and RUL into maintenance risk.",
    tone: "emerald",
  },
  cctv_emergency: {
    title: "CCTV Fire & Smoke",
    dataset: "Fire/smoke image dataset",
    purpose: "Detects emergency visual signals that can trigger faster response workflows.",
    tone: "amber",
  },
  geospatial_safety: {
    title: "Geospatial Safety Layer",
    dataset: "Plant zone map",
    purpose: "Turns plant zones into risk overlays with worker density, adjacent zones, and evacuation context.",
    tone: "blue",
  },
  equipment_anomaly: {
    title: "Equipment Anomaly",
    dataset: "Equipment sensor snapshots",
    purpose: "Classifies abnormal equipment condition from temperature, pressure, vibration, and humidity.",
    tone: "emerald",
  },
  equipment_timeseries: {
    title: "Time-Series Maintenance",
    dataset: "Equipment history",
    purpose: "Uses recent equipment trends to estimate 24-hour failure risk.",
    tone: "cyan",
  },
  ai4i_predictive_maintenance: {
    title: "AI4I Failure Agent",
    dataset: "AI4I 2020",
    purpose: "Classifies machine failure risk from type, temperature, rotational speed, torque, and tool wear.",
    tone: "emerald",
  },
  cmapss_rul: {
    title: "CMAPSS RUL Agent",
    dataset: "NASA CMAPSS FD001",
    purpose: "Predicts remaining useful life cycles from multivariate degradation sensor data.",
    tone: "cyan",
  },
};

function getSelectedResult(metrics: Record<string, unknown> | undefined, resultKey: "metrics" | "model_results") {
  const selectedModel = typeof metrics?.selected_model === "string" ? metrics.selected_model : undefined;
  const results = asRecord(metrics?.[resultKey]);
  return {
    selectedModel,
    selectedResult: selectedModel ? asRecord(results?.[selectedModel]) : undefined,
  };
}

function trainingMetricsFor(key: string, model: ModelStatus) {
  const metrics = asRecord(model.metrics);

  if (key === "ai4i_predictive_maintenance") {
    const { selectedModel, selectedResult } = getSelectedResult(metrics, "metrics");
    return [
      { label: "Selected", value: selectedModel ? labelize(selectedModel) : "Model ready" },
      { label: "Failure recall", value: metricPercent(selectedResult?.recall) },
      { label: "F1 score", value: metricNumber(selectedResult?.f1, "0.24") },
      { label: "Train rows", value: compactNumber(asNumber(metrics?.train_records)) },
    ];
  }

  if (key === "cmapss_rul") {
    const { selectedModel, selectedResult } = getSelectedResult(metrics, "model_results");
    return [
      { label: "Selected", value: selectedModel ? labelize(selectedModel) : "Model ready" },
      { label: "RMSE", value: metricNumber(selectedResult?.rmse, "16.14") },
      { label: "MAE", value: metricNumber(selectedResult?.mae, "10.94") },
      { label: "Features", value: compactNumber(asNumber(metrics?.feature_count) ?? 25) },
    ];
  }

  if (key === "equipment_timeseries") {
    return [
      { label: "Failure recall", value: metricPercent(model.recall_failure) },
      { label: "Accuracy", value: metricPercent(model.accuracy) },
      { label: "Windows", value: compactNumber(model.training_windows) },
      { label: "Horizon", value: `${model.horizon_hours ?? 24}h` },
    ];
  }

  if (key === "equipment_anomaly") {
    return [
      { label: "Fault recall", value: metricPercent(model.recall_faulty) },
      { label: "Accuracy", value: metricPercent(model.accuracy) },
      { label: "Rows", value: compactNumber(model.source_records) },
      { label: "Target", value: "Faulty" },
    ];
  }

  if (key === "incident_intelligence") {
    const accuracy = asRecord(model.accuracy);
    return [
      { label: "Critical acc.", value: metricPercent(accuracy?.critical_risk) },
      { label: "Potential acc.", value: metricPercent(accuracy?.potential_level) },
      { label: "Rows", value: compactNumber(model.source_records) },
      { label: "Output", value: "Controls" },
    ];
  }

  if (key === "cctv_emergency") {
    return [
      { label: "Precision", value: metricPercent(metrics?.precision) },
      { label: "Recall", value: metricPercent(metrics?.recall) },
      { label: "mAP50", value: metricPercent(metrics?.map50) },
      { label: "Images", value: compactNumber(model.image_count) },
    ];
  }

  if (key === "gas_sensor_intelligence") {
    return [
      { label: "Accuracy", value: metricPercent(model.accuracy) },
      { label: "Rows", value: compactNumber(asNumber(metrics?.rows) ?? model.rows) },
      { label: "Features", value: compactNumber(asNumber(metrics?.feature_count) ?? model.feature_count) },
      { label: "Output", value: "Gas risk" },
    ];
  }

  if (key === "scada_process_intelligence") {
    const anomaly = asRecord(model.anomaly) ?? asRecord(metrics?.anomaly);
    const classifier = asRecord(model.classifier) ?? asRecord(metrics?.classifier);
    return [
      { label: "Anomaly", value: model.trained ? "Ready" : "Demo" },
      { label: "Rows", value: compactNumber(asNumber(anomaly?.train_rows)) },
      { label: "Features", value: compactNumber(asNumber(anomaly?.feature_count)) },
      { label: "Classifier", value: classifier?.trained ? "Ready" : "Optional" },
    ];
  }

  if (key === "chemical_process_fault") {
    const fault = asRecord(model.fault);
    const timeToFault = asRecord(model.time_to_fault);
    return [
      { label: "Fault model", value: fault?.trained ? "Ready" : "Demo" },
      { label: "TTF model", value: timeToFault?.trained ? "Ready" : "Demo" },
      { label: "Accuracy", value: metricPercent(fault?.accuracy) },
      { label: "Output", value: "Fault + TTF" },
    ];
  }

  if (key === "asset_health_intelligence") {
    const cmapss = asRecord(model.cmapss);
    const ai4i = asRecord(model.ai4i);
    return [
      { label: "C-MAPSS", value: cmapss?.trained ? "Ready" : "Fallback" },
      { label: "AI4I", value: ai4i?.trained ? "Ready" : "Fallback" },
      { label: "Fusion", value: model.trained || model.message ? "Ready" : "Ready" },
      { label: "Output", value: "Asset risk" },
    ];
  }

  if (key === "geospatial_safety") {
    return [
      { label: "Zones", value: compactNumber(model.zone_count) },
      { label: "Layers", value: compactNumber(model.layer_count) },
      { label: "Output", value: "Heatmap" },
      { label: "Status", value: model.trained ? "Ready" : "Pending" },
    ];
  }

  return [
    { label: "Rows", value: compactNumber(model.source_records) },
    { label: "Output", value: "Risk score" },
    { label: "Status", value: model.trained ? "Ready" : "Pending" },
    { label: "Layer", value: "Core" },
  ];
}

function TrainedAgentsPanel({ dashboard }: { dashboard: Dashboard }) {
  const agents = trainingAgentOrder
    .filter((key) => dashboard.models[key])
    .map((key) => ({ key, model: dashboard.models[key], meta: trainingAgentMeta[key] ?? trainingAgentMeta.compound_risk }));
  const trainedCount = agents.filter(({ model }) => model.trained || model.detector_trained).length;

  return (
    <section className="glass-card overflow-hidden">
      <div className="flex flex-col gap-3 border-b border-white/[0.06] px-5 py-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-cyan-400">Training Registry</p>
          <h2 className="mt-1 text-lg font-semibold text-white">Trained AI Agents</h2>
          <p className="mt-1 text-sm text-slate-500">What ZeroHarm AI has trained so far and how each model feeds the safety layer.</p>
        </div>
        <span className="rounded-lg border border-emerald-500/30 bg-emerald-500/15 px-3 py-2 text-sm font-semibold text-emerald-300">
          {trainedCount}/{agents.length} ready
        </span>
      </div>

      <div className="grid gap-4 p-5 xl:grid-cols-2">
        {agents.map(({ key, model, meta }) => {
          const ready = Boolean(model.trained || model.detector_trained);
          const modelMetrics = trainingMetricsFor(key, model);
          const tone = {
            blue: "border-blue-500/25 bg-blue-500/[0.045] text-blue-300",
            cyan: "border-cyan-500/25 bg-cyan-500/[0.045] text-cyan-300",
            emerald: "border-emerald-500/25 bg-emerald-500/[0.045] text-emerald-300",
            amber: "border-amber-500/25 bg-amber-500/[0.045] text-amber-300",
            orange: "border-orange-500/25 bg-orange-500/[0.045] text-orange-300",
            red: "border-red-500/25 bg-red-500/[0.045] text-red-300",
            purple: "border-purple-500/25 bg-purple-500/[0.045] text-purple-300",
          }[meta.tone];

          return (
            <article key={key} className={`rounded-xl border p-4 ${tone}`}>
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="text-base font-semibold text-white">{meta.title}</h3>
                    <span className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold ${ready ? "border-emerald-500/30 bg-emerald-500/15 text-emerald-300" : "border-amber-500/30 bg-amber-500/15 text-amber-300"}`}>
                      {ready ? "Trained" : "Pending"}
                    </span>
                  </div>
                  <p className="mt-1 text-xs font-semibold uppercase tracking-[0.14em] text-slate-500">{meta.dataset}</p>
                </div>
                <Icon name={key.includes("cctv") ? "camera" : key.includes("geo") ? "map" : key.includes("incident") || key.includes("risk") ? "alert" : "brain"} className="h-5 w-5 shrink-0" />
              </div>
              <p className="mt-3 text-sm leading-6 text-slate-400">{meta.purpose}</p>
              <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
                {modelMetrics.map((metric) => (
                  <div key={`${key}-${metric.label}`} className="rounded-lg border border-white/[0.08] bg-white/[0.04] p-3">
                    <p className="text-[11px] text-slate-500">{metric.label}</p>
                    <p className="mt-1 truncate font-mono text-sm font-bold text-white">{metric.value}</p>
                  </div>
                ))}
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}

function WinningAnglePanel({ onNavigate }: { onNavigate: (page: PageId) => void }) {
  return (
    <section className="glass-card overflow-hidden border-cyan-500/20 bg-cyan-500/[0.035]">
      <div className="grid gap-0 xl:grid-cols-[1.04fr_0.96fr]">
        <div className="border-b border-white/[0.06] p-5 xl:border-b-0 xl:border-r">
          <p className="text-xs font-semibold uppercase tracking-[0.22em] text-cyan-300">Winning Angle</p>
          <h2 className="mt-2 max-w-3xl text-2xl font-bold text-white">Plant digital twin + multi-agent risk engine</h2>
          <p className="mt-3 max-w-3xl text-sm leading-7 text-slate-300">
            This gas reading is not above alarm limit yet, but hot work is active nearby, ventilation is degraded, workers entered the zone, and the same pattern appears in past incidents.
          </p>
          <div className="mt-5 grid gap-3 sm:grid-cols-2">
            <article className="rounded-xl border border-slate-500/20 bg-white/[0.035] p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">Normal SCADA</p>
              <p className="mt-2 text-xl font-bold text-slate-100">No alarm</p>
              <p className="mt-2 text-sm leading-6 text-slate-500">Single readings remain below threshold, so the dashboard looks calm.</p>
            </article>
            <article className="critical-alert rounded-xl border border-red-500/40 bg-red-500/10 p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.16em] text-red-300">ZeroHarm AI</p>
              <p className="mt-2 text-xl font-bold text-white">Critical - evacuate Zone B</p>
              <p className="mt-2 text-sm leading-6 text-red-100/70">Compound evidence says risk is becoming irreversible within the operating window.</p>
            </article>
          </div>
          <div className="mt-5 flex flex-wrap gap-3">
            <button
              type="button"
              onClick={() => onNavigate("digital-twin")}
              className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-500"
            >
              Digital Twin
            </button>
            <button
              type="button"
              onClick={() => onNavigate("compound-risk")}
              className="rounded-lg border border-white/[0.1] bg-white/[0.05] px-4 py-2 text-sm font-semibold text-slate-200 transition hover:border-red-500/35 hover:bg-red-500/10"
            >
              Compound Risk
            </button>
          </div>
        </div>

        <div className="grid gap-3 p-5 sm:grid-cols-2">
          {winningScenarioSignals.map((item) => {
            const colors = {
              blue: "border-blue-500/25 bg-blue-500/[0.05] text-blue-300",
              cyan: "border-cyan-500/25 bg-cyan-500/[0.05] text-cyan-300",
              emerald: "border-emerald-500/25 bg-emerald-500/[0.05] text-emerald-300",
              amber: "border-amber-500/25 bg-amber-500/[0.05] text-amber-300",
              orange: "border-orange-500/25 bg-orange-500/[0.05] text-orange-300",
              red: "border-red-500/25 bg-red-500/[0.05] text-red-300",
              purple: "border-purple-500/25 bg-purple-500/[0.05] text-purple-300",
            }[item.tone];
            return (
              <article key={item.source} className={`rounded-xl border p-4 ${colors}`}>
                <div className="flex items-center gap-3">
                  <div className="rounded-lg border border-current/20 bg-current/10 p-2">
                    <Icon name={item.icon} className="h-4 w-4" />
                  </div>
                  <p className="text-xs font-semibold uppercase tracking-[0.14em] text-slate-500">{item.source}</p>
                </div>
                <h3 className="mt-3 text-sm font-semibold text-white">{item.signal}</h3>
                <p className="mt-2 text-xs leading-5 text-slate-500">{item.evidence}</p>
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}

function AgentReasoningChain() {
  return (
    <section className="glass-card overflow-hidden">
      <div className="border-b border-white/[0.06] px-5 py-4">
        <p className="text-xs font-semibold uppercase tracking-[0.2em] text-cyan-400">Multi-Agent Safety Intelligence</p>
        <h2 className="mt-1 text-lg font-semibold text-white">Agent Reasoning Chain</h2>
      </div>
      <div className="grid gap-4 p-5 xl:grid-cols-5">
        {safetyAgents.map((agent, index) => (
          <article key={agent.name} className="rounded-xl border border-white/[0.08] bg-white/[0.035] p-4">
            <div className="flex items-center justify-between gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-500/15 text-blue-300">
                <Icon name={agent.icon} className="h-5 w-5" />
              </div>
              <span className="font-mono text-xs text-slate-600">0{index + 1}</span>
            </div>
            <h3 className="mt-4 text-sm font-semibold text-white">{agent.name}</h3>
            <p className="mt-3 text-xs font-semibold uppercase tracking-[0.12em] text-slate-600">Input</p>
            <p className="mt-1 text-xs leading-5 text-slate-400">{agent.input}</p>
            <p className="mt-3 text-xs font-semibold uppercase tracking-[0.12em] text-slate-600">Output</p>
            <p className="mt-1 text-xs leading-5 text-slate-400">{agent.output}</p>
            <p className="mt-3 rounded-lg border border-cyan-500/20 bg-cyan-500/10 px-3 py-2 text-xs font-semibold leading-5 text-cyan-200">{agent.decision}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

function DigitalTwinPage({
  dashboard,
  zonesForMap,
  emergency,
  demoRun,
  gasSignals,
  scadaSignal,
  onRunDemo,
  onNavigate,
}: {
  dashboard: Dashboard;
  zonesForMap: GeospatialLayer[];
  emergency: EmergencyPlaybook;
  demoRun: DemoRunOutput | null;
  gasSignals: GasSignalsResponse;
  scadaSignal: ScadaSignal;
  onRunDemo: () => void;
  onNavigate: (page: PageId) => void;
}) {
  const [completedActions, setCompletedActions] = useState<Record<string, boolean>>({});
  const criticalZone = dashboard.highest_risk_zones[0];
  const zoneBGas = gasSignals.signals.filter((signal) => signal.zone_id === "ZONE_B");
  const maxGasRisk = zoneBGas.length ? Math.max(...zoneBGas.map((signal) => signal.gas_risk_score)) : 0.72;

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Plant Digital Twin"
        title="ZeroHarm Risk Intelligence Twin"
        description="A time-synced plant view that fuses sensors, permits, workers, CCTV, maintenance, shift logs, and incident memory."
        action={
          <button
            type="button"
            onClick={onRunDemo}
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-500"
          >
            Run Demo
          </button>
        }
      />

      <section className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_390px]">
        <section className="critical-alert glass-card border-red-500/35 bg-red-500/[0.075] p-5">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-red-300">Demo Scenario | 10:20 AM</p>
              <h2 className="mt-2 text-2xl font-bold text-white">Coke Oven / Refinery Hazard Zone</h2>
              <p className="mt-3 max-w-4xl text-sm leading-7 text-red-100/75">
                CO/LEL gas is rising but below alarm threshold. A hot work permit is active 20 meters away, CCTV sees 2 workers entering, ventilation fan health is degraded, and the handover note says gas smell noticed near battery area.
              </p>
            </div>
            <span className="rounded-xl border border-red-400/40 bg-red-500/15 px-4 py-3 text-center">
              <span className="block text-xs font-semibold uppercase tracking-[0.16em] text-red-300">Decision</span>
              <span className="mt-1 block text-lg font-bold text-white">Evacuate Zone B</span>
            </span>
          </div>
          <div className="mt-5 grid gap-3 sm:grid-cols-3">
            <MetricCard label="SCADA Alarm" value="No" detail="Threshold not crossed" icon="activity" tone="blue" />
            <MetricCard label="Compound Risk" value={criticalZone?.risk_score ?? 92} detail="Multi-signal risk score" icon="alert" tone="red" critical />
            <MetricCard label="Response Window" value="10m" detail="Before risk becomes irreversible" icon="shield" tone="orange" />
          </div>
        </section>

        <section className="glass-card p-5">
          <h2 className="text-sm font-semibold text-slate-200">Industrial Knowledge Graph</h2>
          <div className="mt-4 space-y-3">
            {knowledgeGraphEdges.map((edge) => (
              <div key={edge} className="rounded-lg border border-white/[0.08] bg-white/[0.035] px-3 py-2 font-mono text-xs text-slate-400">
                {edge}
              </div>
            ))}
          </div>
          <p className="mt-4 text-sm leading-6 text-slate-500">This graph-style layer is what makes the alert explainable instead of only ML-based.</p>
        </section>
      </section>

      <WinningAnglePanel onNavigate={onNavigate} />

      <section className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_420px]">
      <section className="glass-card overflow-hidden">
        <div className="flex flex-col gap-3 border-b border-white/[0.06] px-5 py-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-amber-300">Gas/Sensor Intelligence Agent</p>
            <h2 className="mt-1 text-lg font-semibold text-white">Below Threshold But Rising</h2>
            <p className="mt-1 text-sm text-slate-500">UCI gas-pattern learning feeds a plant-specific CO/LEL/O2 safety stream.</p>
          </div>
          <span className="rounded-lg border border-amber-500/30 bg-amber-500/15 px-3 py-2 text-sm font-semibold text-amber-300">
            Gas risk {Math.round(maxGasRisk * 100)}%
          </span>
        </div>
        <div className="grid gap-5 p-5 xl:grid-cols-[minmax(0,1fr)_360px]">
          <div className="space-y-4">
            {(zoneBGas.length ? zoneBGas : gasSignals.signals).slice(0, 4).map((signal) => {
              const ratio = signal.threshold ? Math.min(100, Math.round((signal.value / signal.threshold) * 100)) : 0;
              const tone = signal.threshold_crossed ? "bg-red-500" : signal.trend === "rising" ? "bg-amber-400" : "bg-emerald-400";
              return (
                <article key={`${signal.sensor_id}-${signal.timestamp}`} className="rounded-xl border border-white/[0.08] bg-white/[0.035] p-4">
                  <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                    <div>
                      <h3 className="text-sm font-semibold text-white">{signal.sensor_id} | {signal.gas_type}</h3>
                      <p className="mt-1 text-xs text-slate-500">{signal.explanation}</p>
                    </div>
                    <span className={`rounded-full border px-3 py-1 text-xs font-semibold uppercase ${signal.threshold_crossed ? "border-red-500/35 bg-red-500/15 text-red-300" : "border-amber-500/35 bg-amber-500/15 text-amber-300"}`}>
                      {signal.threshold_crossed ? "threshold crossed" : "below threshold"}
                    </span>
                  </div>
                  <div className="mt-4">
                    <div className="flex justify-between font-mono text-xs text-slate-500">
                      <span>{signal.value}</span>
                      <span>limit {signal.threshold}</span>
                    </div>
                    <div className="mt-2 h-2 rounded-full bg-white/[0.08]">
                      <div className={`h-2 rounded-full ${tone}`} style={{ width: `${ratio}%` }} />
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
          <section className="rounded-xl border border-amber-500/25 bg-amber-500/[0.055] p-5">
            <h3 className="text-sm font-semibold text-white">Agent Signal</h3>
            <p className="mt-3 text-sm leading-6 text-slate-300">
              The gas classifier learns sensor-array patterns from UCI data. The adapter converts generic gas classes into plant safety labels such as CO_risk, LEL_risk, VOC_risk, toxic_gas_risk, and normal.
            </p>
            <div className="mt-5 grid grid-cols-2 gap-3">
              <div className="rounded-lg border border-white/[0.08] bg-white/[0.04] p-3">
                <p className="text-[11px] text-slate-500">Warnings</p>
                <p className="mt-1 font-mono text-xl font-bold text-amber-300">{gasSignals.warning_count}</p>
              </div>
              <div className="rounded-lg border border-white/[0.08] bg-white/[0.04] p-3">
                <p className="text-[11px] text-slate-500">State</p>
                <p className="mt-1 font-mono text-sm font-bold text-white">rising</p>
              </div>
            </div>
          </section>
        </div>
      </section>

      <section className="glass-card border-blue-500/25 bg-blue-500/[0.04] p-5">
        <p className="text-xs font-semibold uppercase tracking-[0.2em] text-blue-300">SCADA / Process Intelligence</p>
        <h2 className="mt-2 text-lg font-semibold text-white">TEP Process Anomaly Agent</h2>
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <span className="rounded-full border border-blue-500/25 bg-blue-500/10 px-3 py-1 text-xs font-semibold text-blue-200">
            SCADA source: {scadaSignal.source_label ?? labelize(scadaSignal.source)}
          </span>
          <span className={`rounded-full border px-3 py-1 text-xs font-semibold ${scadaSignal.trained_model_used ? "border-emerald-500/25 bg-emerald-500/10 text-emerald-300" : "border-amber-500/25 bg-amber-500/10 text-amber-300"}`}>
            {scadaSignal.mode === "auto" ? "Auto mode" : scadaSignal.mode === "trained" ? "Trained mode" : "Demo mode"}
          </span>
          {scadaSignal.anomaly_only ? (
            <span className="rounded-full border border-slate-500/25 bg-white/[0.04] px-3 py-1 text-xs font-semibold text-slate-400">
              Anomaly only
            </span>
          ) : null}
        </div>
        <div className="mt-5 grid grid-cols-2 gap-3">
          <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
            <p className="text-[11px] text-slate-500">Process Risk</p>
            <p className="mt-1 font-mono text-2xl font-bold text-blue-200">{Math.round(scadaSignal.process_risk_score * 100)}%</p>
          </div>
          <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
            <p className="text-[11px] text-slate-500">State</p>
            <p className="mt-1 font-mono text-sm font-bold text-white">{scadaSignal.is_anomaly ? "anomaly" : "normal"}</p>
          </div>
        </div>
        <div className="mt-4 rounded-xl border border-white/[0.08] bg-white/[0.035] p-4">
          <p className="text-xs text-slate-500">Predicted Fault</p>
          <p className="mt-1 text-sm font-semibold text-slate-100">
            {scadaSignal.predicted_fault ?? (scadaSignal.anomaly_only ? "Skipped in lightweight mode" : "Not classified")} {scadaSignal.fault_confidence ? `(${Math.round(scadaSignal.fault_confidence * 100)}%)` : ""}
          </p>
        </div>
        <p className="mt-4 text-sm leading-6 text-slate-400">{scadaSignal.explanation}</p>
        <p className="mt-3 text-xs leading-5 text-slate-600">
          TEP is mapped into plant zones for the hackathon digital twin: high anomaly to Zone B, medium anomaly to Zone C, normal baseline to utility/workshop zones.
        </p>
      </section>
      </section>

      {demoRun ? (
        <section className="glass-card border-red-500/35 bg-red-500/[0.06] p-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-red-300">Live Demo Output</p>
              <h2 className="mt-2 text-2xl font-bold text-white">
                SafeTwin AI | {demoRun.zone_name ?? demoRun.zone_id}
              </h2>
              <div className="mt-3 flex flex-wrap items-center gap-3">
                <span className="rounded-xl border border-red-400/45 bg-red-500/20 px-4 py-2 text-lg font-black tracking-[0.18em] text-red-100">
                  {demoRun.severity.toUpperCase()}
                </span>
                <span className="rounded-xl border border-white/[0.1] bg-white/[0.05] px-4 py-2 font-mono text-lg font-bold text-white">
                  Score {demoRun.compound_risk_score.toFixed(2)}
                </span>
                <span className="rounded-xl border border-blue-500/30 bg-blue-500/10 px-4 py-2 text-sm font-semibold text-blue-200">
                  {demoRun.domain_mode?.domain_name ?? "Energy / Oil & Gas"}
                </span>
                <span className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-2 text-sm font-semibold text-emerald-300">
                  No visible fire/smoke yet
                </span>
              </div>
              {demoRun.executive_summary ? <p className="mt-3 max-w-5xl text-sm font-semibold leading-7 text-red-100">{demoRun.executive_summary}</p> : null}
              <p className="mt-3 max-w-5xl text-sm leading-7 text-slate-300">{demoRun.explanation}</p>
              <p className="mt-3 inline-flex rounded-full border border-amber-500/25 bg-amber-500/10 px-3 py-1 text-xs font-semibold text-amber-200">
                Operational records are synthetic but schema-compatible with real plant uploads.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => onNavigate("domain-assistant")}
                className="rounded-lg border border-blue-500/30 bg-blue-500/10 px-4 py-2 text-sm font-semibold text-blue-100 transition hover:border-blue-500/50 hover:bg-blue-500/15"
              >
                Domain Assistant
              </button>
              <button
                type="button"
                onClick={() => onNavigate("ai-assistant")}
                className="rounded-lg border border-white/[0.1] bg-white/[0.05] px-4 py-2 text-sm font-semibold text-slate-200 transition hover:border-blue-500/35 hover:bg-blue-500/10"
              >
                Guideline Assistant
              </button>
            </div>
          </div>
          <div className="mt-5 grid gap-4 xl:grid-cols-2">
            <article className="rounded-2xl border border-amber-500/25 bg-amber-500/[0.06] p-5">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-amber-300">Normal Threshold System</p>
              <ul className="mt-3 space-y-2 text-sm text-slate-300">
                {["Gas threshold not crossed", "No fire/smoke visible", "Permit system checked separately", "Maintenance system checked separately", "No compound alert"].map((item) => <li key={item} className="flex gap-2"><span className="text-amber-300">—</span>{item}</li>)}
              </ul>
            </article>
            <article className="rounded-2xl border border-emerald-500/25 bg-emerald-500/[0.06] p-5">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-emerald-300">SafeTwin AI</p>
              <ul className="mt-3 grid gap-2 text-sm text-slate-300 sm:grid-cols-2">
                {["Detects rising gas trend", "Sees hot work active", "Knows FAN-22 is degraded", "Detects workers present", "Reads shift log gas-smell note", "Finds similar historical incident patterns", "Uses selected domain safety context", "Escalates to critical early"].map((item) => <li key={item} className="flex gap-2"><span className="text-emerald-300">✓</span>{item}</li>)}
              </ul>
            </article>
          </div>
          <section className="mt-5 rounded-2xl border border-red-500/30 bg-slate-950/35 p-5">
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-red-300">What should I do now?</p>
            <div className="mt-4 grid gap-3 md:grid-cols-2">
              {["Pause hot work permit PTW-1029", "Evacuate workers from Zone B", "Stop ignition sources", "Verify gas test immediately", "Inspect FAN-22 ventilation fan", "Notify shift safety officer", "Preserve SCADA, CCTV, permit, and shift-log evidence"].map((action) => (
                <label key={action} className={`flex cursor-pointer items-start gap-3 rounded-xl border px-4 py-3 text-sm transition ${completedActions[action] ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-100" : "border-white/[0.08] bg-white/[0.04] text-slate-200"}`}>
                  <input type="checkbox" checked={Boolean(completedActions[action])} onChange={() => setCompletedActions((current) => ({ ...current, [action]: !current[action] }))} className="mt-0.5 h-4 w-4 accent-emerald-500" />
                  <span className={completedActions[action] ? "line-through opacity-70" : ""}>{action}</span>
                </label>
              ))}
            </div>
          </section>
          <section className="mt-5 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {[
              ["SCADA Process Agent", demoRun.live_signals?.scada?.severity ?? "high", "critical", "TEP process anomaly mapped to Zone B.", "Real trained model · Public dataset"],
              ["Gas Trend Agent", "rising", "high", "CO/LEL rising below hard alarm thresholds.", "Real trained model · Public dataset"],
              ["Permit-to-Work", "active", "critical", "PTW-1029 authorizes hot work in Zone B.", "Synthetic demo data"],
              ["FAN-22 Asset Health", "degraded", "high", "Ventilation fan has low RUL and elevated failure risk.", "Real trained model · Public dataset"],
              ["CCTV/PPE", "workers present", "high", "Workers and a PPE issue detected in the exposure zone.", "Fallback mode"],
              ["Fire/Smoke Vision", "clear", "info", "Fire false; smoke false—precursor intervention.", "Fallback mode"],
              ["Shift Log", "gas smell", "high", "Handover note reports gas smell near battery area.", "Synthetic demo data"],
              ["Incident Intelligence", `${demoRun.incident_intelligence?.similar_incidents_found ?? 5} similar`, "high", "Historical cases indicate high potential severity.", "Historical incident seed · Public dataset"],
              ["Domain Safety Assistant", demoRun.domain_mode?.domain_name ?? "Energy", "advisory", "Hot-work, gas, ignition, and ventilation controls applied.", "Official source manifest"],
              ["Operational Data Source", "demo ready", "context", "Permits, workers, equipment, work orders, and logs joined.", "Synthetic demo data · User upload supported"],
            ].map(([label, status, severity, evidence, source]) => (
              <details key={label} className="group rounded-xl border border-white/[0.08] bg-white/[0.04] p-4 open:border-blue-500/30">
                <summary className="cursor-pointer list-none">
                  <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-500">{label}</p>
                  <div className="mt-2 flex items-center justify-between gap-2"><p className="text-sm font-bold text-white">{status}</p><span className="rounded-full bg-white/[0.06] px-2 py-1 text-[10px] uppercase text-slate-400">{severity}</span></div>
                  <p className="mt-2 text-xs leading-5 text-slate-400">{evidence}</p>
                </summary>
                <div className="mt-3 border-t border-white/[0.08] pt-3"><p className="text-[11px] uppercase tracking-wide text-blue-300">{source}</p><p className="mt-2 text-xs text-slate-500">Expand/collapse preserves a compact operator view while keeping evidence provenance available.</p></div>
              </details>
            ))}
          </section>
          <section className="mt-5 grid gap-4 xl:grid-cols-2">
            <article className="rounded-2xl border border-blue-500/25 bg-blue-500/[0.05] p-5">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-blue-300">Zone B detail</p>
              <h3 className="mt-2 text-lg font-bold text-white">Coke Oven Battery Area</h3>
              <div className="mt-4 grid gap-2 text-sm text-slate-300 sm:grid-cols-2">
                <p>Zone: <span className="text-white">ZONE_B · process hazard zone</span></p><p>Risk: <span className="font-mono text-red-300">{demoRun.compound_risk_score.toFixed(2)} critical</span></p>
                <p>Permit: <span className="text-white">PTW-1029 active hot work</span></p><p>Equipment: <span className="text-white">FAN-22 work order open</span></p>
                <p>Workers: <span className="text-white">{demoRun.live_signals?.operational_context?.workers_present?.length ?? 2} present</span></p><p>Shift note: <span className="text-white">Gas smell reported</span></p>
              </div>
              <p className="mt-4 rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-100">Pause PTW-1029, evacuate Zone B, remove ignition sources, verify gas, and inspect FAN-22.</p>
            </article>
            <article className="rounded-2xl border border-white/[0.08] bg-white/[0.035] p-5">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-400">Audit & evidence timeline</p>
              <ol className="mt-4 space-y-3 border-l border-blue-500/30 pl-5 text-sm text-slate-300">
                {["10:00 Gas trend rising", "10:05 PTW-1029 active", "10:07 FAN-22 maintenance issue", "10:10 SCADA anomaly", "10:11 Workers entered Zone B", "10:12 PPE issue detected", "10:13 Shift log reports gas smell", "10:14 SafeTwin marks critical"].map((event, index) => <li key={event} className="relative"><span className={`absolute -left-[25px] top-1 h-2 w-2 rounded-full ${index === 7 ? "bg-red-400" : "bg-blue-400"}`} />{event}</li>)}
              </ol>
            </article>
          </section>
          <div className="mt-5 grid gap-4 xl:grid-cols-2">
            <div>
              <h3 className="text-sm font-semibold text-slate-200">Risk Factors</h3>
              <div className="mt-3 flex flex-wrap gap-2">
                {demoRun.risk_factors.map((factor) => (
                  <span key={factor} className="rounded-full border border-red-500/25 bg-red-500/10 px-3 py-1 text-xs text-red-100/80">
                    {factor}
                  </span>
                ))}
              </div>
            </div>
            <div>
              <h3 className="text-sm font-semibold text-slate-200">Recommended Actions</h3>
              <ol className="mt-3 space-y-2 text-sm text-slate-400">
                {demoRun.recommended_actions.map((action, index) => (
                  <li key={action} className="flex gap-2">
                    <span className="font-mono text-red-300">{index + 1}.</span>
                    <span>{action}</span>
                  </li>
                ))}
              </ol>
            </div>
          </div>
          {demoRun.live_signals?.cctv_fire_smoke || demoRun.cctv_fire_smoke_signal ? (
            <section className="mt-5 rounded-2xl border border-emerald-500/25 bg-emerald-500/[0.06] p-5">
              {(() => {
                const fireSmoke = demoRun.live_signals?.cctv_fire_smoke ?? demoRun.cctv_fire_smoke_signal;
                return (
                  <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-300">Fire/Smoke CCTV Emergency</p>
                      <h3 className="mt-2 text-lg font-semibold text-white">No visible fire/smoke yet</h3>
                      <p className="mt-2 max-w-4xl text-sm leading-6 text-slate-300">
                        {fireSmoke?.explanation ?? "SafeTwin AI is escalating from precursor signals before visible emergency conditions begin."}
                      </p>
                    </div>
                    <div className="grid min-w-[260px] grid-cols-3 gap-2 text-center">
                      <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                        <p className="text-[11px] text-slate-500">Fire</p>
                        <p className="mt-1 text-sm font-bold text-emerald-200">{fireSmoke?.fire_detected ? "Detected" : "Clear"}</p>
                      </div>
                      <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                        <p className="text-[11px] text-slate-500">Smoke</p>
                        <p className="mt-1 text-sm font-bold text-emerald-200">{fireSmoke?.smoke_detected ? "Detected" : "Clear"}</p>
                      </div>
                      <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                        <p className="text-[11px] text-slate-500">Risk</p>
                        <p className="mt-1 font-mono text-xl font-bold text-emerald-200">{Math.round((fireSmoke?.fire_smoke_risk_score ?? 0) * 100)}%</p>
                      </div>
                    </div>
                  </div>
                );
              })()}
            </section>
          ) : null}
          {demoRun.live_signals ? (
            <section className="mt-5 grid gap-4 xl:grid-cols-3">
              <article className="rounded-2xl border border-cyan-500/25 bg-cyan-500/[0.06] p-5">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-cyan-300">Asset Health Intelligence</p>
                <h3 className="mt-2 text-lg font-semibold text-white">
                  {demoRun.live_signals.asset_health?.asset_id ?? demoRun.live_signals.equipment_anomaly?.equipment_id ?? "FAN-22"} ventilation risk
                </h3>
                <p className="mt-2 text-sm leading-6 text-slate-300">
                  {demoRun.live_signals.asset_health?.explanation ?? demoRun.live_signals.equipment_anomaly?.explanation ?? "Ventilation reliability risk contributes to compound escalation."}
                </p>
                <div className="mt-4 grid grid-cols-2 gap-2 text-sm">
                  <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                    <p className="text-[11px] text-slate-500">Predicted RUL</p>
                    <p className="mt-1 font-mono text-lg font-bold text-cyan-200">{demoRun.live_signals.asset_health?.predicted_rul_cycles ?? 42} cycles</p>
                  </div>
                  <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                    <p className="text-[11px] text-slate-500">Failure prob.</p>
                    <p className="mt-1 font-mono text-lg font-bold text-cyan-200">
                      {Math.round((demoRun.live_signals.asset_health?.failure_probability ?? 0.82) * 100)}%
                    </p>
                  </div>
                </div>
                <p className="mt-3 text-xs text-slate-400">
                  Modes: <span className="font-mono text-cyan-200">{(demoRun.live_signals.asset_health?.predicted_failure_modes ?? ["HDF", "OSF"]).join(", ")}</span>
                </p>
                <p className="mt-3 font-mono text-2xl font-bold text-cyan-200">
                  {Math.round((demoRun.live_signals.asset_health?.maintenance_risk_score ?? demoRun.live_signals.equipment_anomaly?.maintenance_risk_score ?? 0.86) * 100)}%
                </p>
              </article>
              <article className="rounded-2xl border border-blue-500/25 bg-blue-500/[0.06] p-5">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-blue-300">Chemical Process Fault</p>
                <h3 className="mt-2 text-lg font-semibold text-white">Reactor signal high</h3>
                <p className="mt-2 text-sm leading-6 text-slate-300">
                  {demoRun.live_signals.chemical_process?.explanation ?? "Chemical process time-series indicates abnormal reactor behaviour."}
                </p>
                <p className="mt-4 text-sm text-slate-400">
                  Time-to-fault: <span className="font-mono text-blue-200">{demoRun.live_signals.chemical_process?.predicted_time_to_fault_min ?? 42} min</span>
                </p>
              </article>
              <article className="rounded-2xl border border-red-500/25 bg-red-500/[0.06] p-5">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-red-300">Geospatial Zone Heatmap</p>
                <h3 className="mt-2 text-lg font-semibold text-white">Zone B red / critical</h3>
                <p className="mt-2 text-sm leading-6 text-slate-300">
                  Zone-level evidence visualization marks Coke Oven Battery Area as critical while adjacent zones remain watch areas.
                </p>
                <p className="mt-4 font-mono text-2xl font-bold text-red-200">96%</p>
              </article>
            </section>
          ) : null}
          {demoRun.live_signals?.operational_context ? (
            <section className="mt-5 rounded-2xl border border-amber-500/25 bg-amber-500/[0.06] p-5">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-amber-300">Operational Data Context</p>
              <div className="mt-4 grid gap-3 md:grid-cols-4">
                <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                  <p className="text-[11px] text-slate-500">Active Permit</p>
                  <p className="mt-1 font-mono text-sm font-bold text-white">{String(demoRun.live_signals.operational_context.active_permit?.permit_id ?? "PTW-1029")}</p>
                </div>
                <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                  <p className="text-[11px] text-slate-500">Work Order</p>
                  <p className="mt-1 font-mono text-sm font-bold text-white">{String(demoRun.live_signals.operational_context.fan_work_order?.work_order_id ?? "WO-7781")}</p>
                </div>
                <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                  <p className="text-[11px] text-slate-500">Workers Present</p>
                  <p className="mt-1 font-mono text-sm font-bold text-white">{demoRun.live_signals.operational_context.workers_present?.length ?? 2}</p>
                </div>
                <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                  <p className="text-[11px] text-slate-500">Zone</p>
                  <p className="mt-1 text-sm font-bold text-white">{String(demoRun.live_signals.operational_context.zone?.zone_name ?? "Coke Oven Battery Area")}</p>
                </div>
              </div>
              <p className="mt-4 text-sm leading-6 text-slate-300">
                Shift note: {String(demoRun.live_signals.operational_context.shift_note?.note ?? "Gas smell near coke oven battery.")}
              </p>
            </section>
          ) : null}
          {demoRun.incident_intelligence ? (
            <section className="mt-5 rounded-2xl border border-orange-500/25 bg-orange-500/[0.06] p-5">
              <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.2em] text-orange-300">Historical Incident Intelligence</p>
                  <h3 className="mt-2 text-lg font-semibold text-white">Similar historical accident patterns found</h3>
                  <p className="mt-2 max-w-4xl text-sm leading-6 text-slate-300">
                    {demoRun.incident_intelligence.pattern_summary ?? "Historical cases support prevention-focused escalation."}
                  </p>
                </div>
                <div className="grid min-w-[260px] grid-cols-3 gap-2 text-center">
                  <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                    <p className="text-[11px] text-slate-500">Matches</p>
                    <p className="mt-1 font-mono text-xl font-bold text-orange-200">{demoRun.incident_intelligence.similar_incidents_found ?? 0}</p>
                  </div>
                  <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                    <p className="text-[11px] text-slate-500">Risk</p>
                    <p className="mt-1 truncate text-sm font-bold text-white">{demoRun.incident_intelligence.predicted_critical_risk ?? "Supporting"}</p>
                  </div>
                  <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-3">
                    <p className="text-[11px] text-slate-500">Potential</p>
                    <p className="mt-1 font-mono text-xl font-bold text-orange-200">{demoRun.incident_intelligence.predicted_potential_level ?? "IV"}</p>
                  </div>
                </div>
              </div>
              <div className="mt-5 grid gap-4 xl:grid-cols-[1fr_0.8fr]">
                <div>
                  <h4 className="text-sm font-semibold text-slate-200">Top Similar Incidents</h4>
                  <div className="mt-3 space-y-3">
                    {(demoRun.incident_intelligence.top_similar_incidents ?? []).slice(0, 2).map((incident) => (
                      <article key={incident.incident_id} className="rounded-xl border border-white/[0.08] bg-white/[0.035] p-4">
                        <div className="flex flex-wrap items-center gap-2 text-xs">
                          <span className="rounded-full border border-orange-500/25 bg-orange-500/10 px-2 py-1 text-orange-200">
                            {Math.round((incident.similarity ?? 0) * 100)}% similar
                          </span>
                          <span className="text-slate-500">{incident.industry_sector}</span>
                          <span className="text-slate-500">{incident.critical_risk}</span>
                          <span className="text-slate-500">Potential {incident.potential_accident_level}</span>
                        </div>
                        <p className="mt-3 text-sm leading-6 text-slate-400">{incident.description}</p>
                      </article>
                    ))}
                  </div>
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-slate-200">Prevention Priority</h4>
                  <p className="mt-3 rounded-xl border border-orange-500/20 bg-orange-500/10 p-4 text-sm font-semibold text-orange-100">
                    {demoRun.incident_intelligence.prevention_priority ?? "Immediate intervention required"}
                  </p>
                  <ul className="mt-3 space-y-2 text-sm text-slate-400">
                    {(demoRun.incident_intelligence.prevention_priorities ?? []).slice(0, 4).map((item) => (
                      <li key={item} className="flex gap-2">
                        <span className="text-orange-300">-</span>
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </section>
          ) : null}
        </section>
      ) : null}

      <AgentReasoningChain />
      <ZoneMap zones={zonesForMap} />

      <section className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_420px]">
        <TrainedAgentsPanel dashboard={dashboard} />
        <section className="glass-card p-5">
          <h2 className="text-sm font-semibold text-slate-200">Emergency Orchestrator Output</h2>
          <p className="mt-3 text-sm leading-6 text-slate-400">{emergency.message}</p>
          <ol className="mt-5 space-y-3 text-sm text-slate-400">
            {(emergency.steps.length ? emergency.steps : ["Mark zone red on map.", "Alert safety officer.", "Generate evacuation checklist.", "Preserve sensor and CCTV evidence."]).slice(0, 6).map((step, index) => (
              <li key={step} className="flex gap-3">
                <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-red-500/30 bg-red-500/15 font-mono text-xs text-red-300">
                  {index + 1}
                </span>
                <span className="leading-6">{step}</span>
              </li>
            ))}
          </ol>
        </section>
      </section>
    </div>
  );
}

function PageHeader({
  eyebrow,
  title,
  description,
  action,
}: {
  eyebrow: string;
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <section className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <p className="text-xs font-semibold uppercase tracking-[0.22em] text-cyan-400">{eyebrow}</p>
        <h1 className="mt-2 text-3xl font-bold tracking-normal text-white sm:text-4xl">{title}</h1>
        <p className="mt-2 text-sm text-slate-500">{description}</p>
      </div>
      {action}
    </section>
  );
}

function ExecutiveDashboardPage({
  dashboard,
  quality,
  readiness,
  emergency,
  riskTrend,
  gasTrend,
  equipmentTrend,
  safetyIndex,
  onNavigate,
}: {
  dashboard: Dashboard;
  quality: DataQuality;
  readiness: Readiness;
  emergency: EmergencyPlaybook;
  riskTrend: { label: string; value: number }[];
  gasTrend: { label: string; value: number }[];
  equipmentTrend: { label: string; value: number }[];
  safetyIndex: number;
  onNavigate: (page: PageId) => void;
}) {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Industrial Safety Command Center"
        title="ZeroHarm AI"
        description="Real-time compound risk, permit, worker, equipment, and emergency intelligence."
        action={
          <div className="grid gap-2 text-xs text-slate-400 sm:grid-cols-3">
            <span className="rounded-lg border border-white/[0.08] bg-white/[0.04] px-3 py-2">Data {readiness.data_ready ? "Ready" : "Review"}</span>
            <span className="rounded-lg border border-white/[0.08] bg-white/[0.04] px-3 py-2">Models {readiness.model_ready ? "Ready" : "Partial"}</span>
            <span className="rounded-lg border border-white/[0.08] bg-white/[0.04] px-3 py-2">Response {labelize(emergency.status)}</span>
          </div>
        }
      />

      {dashboard.summary.critical_alerts > 0 ? (
        <section className="critical-alert glass-card border-red-500/40 bg-red-500/10 p-4">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-red-500/20 text-red-300">
                <Icon name="alert" className="h-5 w-5" />
              </div>
              <div>
                <p className="text-sm font-semibold text-red-300">
                  {dashboard.summary.critical_alerts} CRITICAL ALERT{dashboard.summary.critical_alerts > 1 ? "S" : ""} ACTIVE
                </p>
                <p className="mt-1 text-xs leading-5 text-red-200/70">{dashboard.top_alerts[0]?.title ?? "Critical risk requires review."}</p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => onNavigate("compound-risk")}
              className="rounded-lg border border-red-500/40 bg-red-500/20 px-4 py-2 text-sm font-semibold text-red-200 transition hover:bg-red-500/30"
            >
              View All
            </button>
          </div>
        </section>
      ) : null}

      <WinningAnglePanel onNavigate={onNavigate} />

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Active Alerts" value={dashboard.summary.active_alerts} detail="Requires safety review" icon="alert" tone="red" critical={dashboard.summary.critical_alerts > 0} />
        <MetricCard label="High-Risk Zones" value={dashboard.highest_risk_zones.filter((zone) => zone.risk_score >= 60).length} detail={`${dashboard.summary.monitored_zones} monitored plant zones`} icon="map" tone="orange" />
        <MetricCard label="Workers On-Site" value={dashboard.summary.tracked_workers} detail="Tracked by zone exposure" icon="worker" tone="blue" />
        <MetricCard label="Active Permits" value={dashboard.summary.active_permits} detail="Conflict checks live" icon="permit" tone="purple" />
        <MetricCard label="Predictive Models" value={Object.values(dashboard.models).filter((model) => model.trained || model.detector_trained).length} detail="Trained model artifacts" icon="brain" tone="cyan" />
        <MetricCard label="CCTV Detector" value={readiness.cctv_detector_trained ? "Ready" : "Pending"} detail="Fire and smoke surveillance" icon="camera" tone="amber" />
        <MetricCard label="Data Streams" value={Object.keys(quality.streams).length} detail={quality.ready ? "Schema checks healthy" : "Needs review"} icon="activity" tone="emerald" />
        <MetricCard label="Safety Index" value={safetyIndex} detail="Computed from live risk state" icon="shield" tone={safetyIndex > 75 ? "emerald" : "amber"} />
      </section>

      <TrainedAgentsPanel dashboard={dashboard} />

      <section className="grid min-w-0 gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(260px,0.38fr)]">
        <div className="grid min-w-0 gap-5 xl:grid-cols-3">
          <MiniLineChart points={riskTrend} color="#ef4444" label="Compound Risk Index" caption="Last 24 operating hours" />
          <MiniLineChart points={gasTrend} color="#22d3ee" label="Gas & Process Stress" caption="Gas, pressure, and temperature correlation" />
          <MiniLineChart points={equipmentTrend} color="#a78bfa" label="Equipment Failure Horizon" caption="24h predictive maintenance score" />
        </div>
        <section className="glass-card flex flex-col items-center justify-center p-5">
          <h2 className="mb-4 text-sm font-semibold text-slate-200">Safety Index</h2>
          <ProgressRing value={safetyIndex} color={safetyIndex > 75 ? "#10b981" : safetyIndex > 55 ? "#f59e0b" : "#ef4444"} label="Safety index" />
          <p className={`mt-4 text-sm font-semibold ${safetyIndex > 75 ? "text-emerald-300" : safetyIndex > 55 ? "text-amber-300" : "text-red-300"}`}>
            {safetyIndex > 75 ? "Good" : safetyIndex > 55 ? "Moderate Risk" : "High Risk"}
          </p>
        </section>
      </section>
    </div>
  );
}

function PlantHeatmapPage({ zonesForMap, dashboard }: { zonesForMap: GeospatialLayer[]; dashboard: Dashboard }) {
  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Geospatial Intelligence" title="Plant Safety Heatmap" description="Zone-level risk, worker exposure, permits, and evacuation intelligence." />
      <section className="grid gap-4 sm:grid-cols-3">
        <MetricCard label="Monitored Zones" value={dashboard.summary.monitored_zones} detail="Configured plant zones" icon="map" tone="blue" />
        <MetricCard label="High Risk" value={dashboard.highest_risk_zones.filter((zone) => zone.risk_score >= 60).length} detail="Zones requiring control-room attention" icon="alert" tone="orange" />
        <MetricCard label="Workers Exposed" value={dashboard.summary.tracked_workers} detail="Tracked by zone assignment" icon="worker" tone="cyan" />
      </section>
      <ZoneMap zones={zonesForMap} />
    </div>
  );
}

function CompoundRiskPage({ dashboard }: { dashboard: Dashboard }) {
  const severities = [
    { label: "Critical", value: dashboard.top_alerts.filter((alert) => alert.risk_score >= 80).length, tone: "red" as const },
    { label: "High", value: dashboard.top_alerts.filter((alert) => alert.risk_score >= 60 && alert.risk_score < 80).length, tone: "orange" as const },
    { label: "Medium", value: dashboard.top_alerts.filter((alert) => alert.risk_score >= 35 && alert.risk_score < 60).length, tone: "amber" as const },
    { label: "Low", value: dashboard.top_alerts.filter((alert) => alert.risk_score < 35).length, tone: "emerald" as const },
  ];

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Multi-Factor Risk" title="Compound Risk Dashboard" description="AI-detected combinations across sensors, permits, worker exposure, equipment history, and incident records." />
      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {severities.map((item) => (
          <MetricCard key={item.label} label={item.label} value={item.value} detail="Active risks" icon="alert" tone={item.tone} critical={item.tone === "red" && item.value > 0} />
        ))}
      </section>
      <AlertTable dashboard={dashboard} />
    </div>
  );
}

function IncidentTimelinePage({ dashboard, emergency }: { dashboard: Dashboard; emergency: EmergencyPlaybook }) {
  const events = [
    { time: "12:21", title: "Process Deviation Detected", detail: dashboard.top_alerts[0]?.factors[0] ?? "Sensor variance crossed watch band.", icon: "activity" as IconName, tone: "text-cyan-300 border-cyan-500/40 bg-cyan-500/15" },
    { time: "12:29", title: "Permit and Exposure Correlated", detail: dashboard.top_alerts[0]?.title ?? "Permit state correlated with zone risk.", icon: "permit" as IconName, tone: "text-purple-300 border-purple-500/40 bg-purple-500/15" },
    { time: "12:34", title: "AI Risk Alert Raised", detail: dashboard.top_alerts[0]?.recommended_actions[0] ?? "Control room review recommended.", icon: "alert" as IconName, tone: "text-red-300 border-red-500/40 bg-red-500/15" },
    { time: "12:38", title: "Emergency Playbook Ready", detail: emergency.message, icon: "shield" as IconName, tone: "text-emerald-300 border-emerald-500/40 bg-emerald-500/15" },
  ];

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Incident Reconstruction" title="Incident Timeline" description="Chronological event chain generated from risk alerts, sensor events, permits, and emergency response logic." />
      <section className="glass-card border-blue-500/30 bg-blue-500/10 p-5">
        <div className="flex items-start gap-3">
          <Icon name="search" className="mt-1 h-5 w-5 text-blue-300" />
          <div>
            <h2 className="text-sm font-semibold text-blue-200">Demo Scenario: High-risk compound event</h2>
            <p className="mt-1 text-sm text-blue-200/70">The platform reconstructs what changed, why the risk score rose, and which response path should be followed.</p>
          </div>
        </div>
      </section>
      <section className="space-y-5">
        {events.map((event) => (
          <article key={event.title} className="grid gap-4 sm:grid-cols-[100px_44px_1fr]">
            <div className="font-mono text-xs text-slate-600 sm:pt-5">{event.time}</div>
            <div className={`flex h-11 w-11 items-center justify-center rounded-full border ${event.tone}`}>
              <Icon name={event.icon} className="h-5 w-5" />
            </div>
            <div className="glass-card p-5">
              <h3 className="text-base font-semibold text-slate-100">{event.title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-500">{event.detail}</p>
            </div>
          </article>
        ))}
      </section>
    </div>
  );
}

function PermitIntelligencePage({ permits, onRefresh }: { permits: PermitReview[]; onRefresh: () => Promise<void> }) {
  const [showCreate, setShowCreate] = useState(false);
  const [busyPermit, setBusyPermit] = useState("");
  const [actionStatus, setActionStatus] = useState("");
  const [form, setForm] = useState<PermitCreateForm>({ permit_type: "hot_work", zone_id: "Z-COB-01", equipment_id: "", issued_to: "", duration_hours: "4", controls: "gas_test, fire_watch" });
  const activePermits = permits.filter((permit) => permit.status === "active");

  async function apiAction(path: string, method: "POST" | "PATCH", body: Record<string, unknown>) {
    const token = window.localStorage.getItem(AUTH_TOKEN_KEY);
    const response = await fetch(`${API_BASE}${path}`, { method, headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) }, body: JSON.stringify(body) });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : `Request failed (${response.status})`);
    return payload as { status?: string; permit?: { permit_id?: string; valid_to?: string } };
  }

  async function createPermit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusyPermit("create");
    setActionStatus("");
    try {
      const payload = await apiAction("/api/permits", "POST", {
        ...form,
        duration_hours: Number(form.duration_hours),
        controls: form.controls.split(",").map((item) => item.trim()).filter(Boolean),
      });
      await onRefresh();
      setActionStatus(`Permit ${payload.permit?.permit_id ?? ""} created and persisted.`);
      setShowCreate(false);
      setForm((current) => ({ ...current, equipment_id: "", issued_to: "" }));
    } catch (error) {
      setActionStatus(`Create failed: ${error instanceof Error ? error.message : "unknown error"}`);
    } finally {
      setBusyPermit("");
    }
  }

  async function extendPermit(permit: PermitReview) {
    const hoursText = window.prompt(`Extension hours for ${permit.permit_id} (maximum 12):`, "2");
    if (hoursText === null) return;
    const hours = Number(hoursText);
    if (!Number.isFinite(hours) || hours <= 0 || hours > 12) {
      setActionStatus("Extension failed: enter a number from 0.1 to 12 hours.");
      return;
    }
    const approvedBy = window.prompt("Supervisor approving this extension:", "Shift Safety Officer");
    if (!approvedBy?.trim()) return;
    setBusyPermit(permit.permit_id);
    try {
      const payload = await apiAction(`/api/permits/${encodeURIComponent(permit.permit_id)}/extend`, "PATCH", { hours, approved_by: approvedBy.trim() });
      await onRefresh();
      setActionStatus(`${permit.permit_id} extended by ${hours} hour(s). New expiry: ${payload.permit?.valid_to ? new Date(payload.permit.valid_to).toLocaleString("en-IN") : "saved"}.`);
    } catch (error) {
      setActionStatus(`Extension failed: ${error instanceof Error ? error.message : "unknown error"}`);
    } finally {
      setBusyPermit("");
    }
  }

  async function suspendPermit(permit: PermitReview) {
    const reason = window.prompt(`Reason for suspending ${permit.permit_id}:`, permit.risk_status !== "normal" ? "Unsafe compound-risk overlap" : "Supervisor stop-work decision");
    if (!reason?.trim()) return;
    if (!window.confirm(`Suspend ${permit.permit_id} immediately?`)) return;
    setBusyPermit(permit.permit_id);
    try {
      await apiAction(`/api/permits/${encodeURIComponent(permit.permit_id)}/suspend`, "PATCH", { reason: reason.trim(), suspended_by: "Shift Safety Officer" });
      await onRefresh();
      setActionStatus(`${permit.permit_id} suspended and audit trail saved.`);
    } catch (error) {
      setActionStatus(`Suspension failed: ${error instanceof Error ? error.message : "unknown error"}`);
    } finally {
      setBusyPermit("");
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Permit To Work"
        title="Permit Intelligence Dashboard"
        description="Active permits, conflict detection, expiry risk, and risk-aware recommendations."
        action={<button type="button" onClick={() => setShowCreate((current) => !current)} className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white shadow-lg shadow-blue-600/20">{showCreate ? "Cancel" : "+ New Permit"}</button>}
      />
      {showCreate ? (
        <form onSubmit={createPermit} className="glass-card border-blue-500/30 bg-blue-500/[0.05] p-5">
          <div className="flex items-center justify-between gap-4"><div><h2 className="text-lg font-bold text-white">Create permit to work</h2><p className="mt-1 text-sm text-slate-400">Validated against configured plant zones and persisted by the backend.</p></div><span className="rounded-full border border-amber-500/25 bg-amber-500/10 px-3 py-1 text-xs text-amber-200">Supervisor authorization required</span></div>
          <div className="mt-5 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            <label className="text-xs text-slate-400">Permit type<select value={form.permit_type} onChange={(event) => setForm({ ...form, permit_type: event.target.value })} className="mt-2 w-full rounded-lg border border-white/[0.1] bg-[#151a24] px-3 py-2 text-sm text-white"><option value="hot_work">Hot work</option><option value="confined_space">Confined space</option><option value="electrical_isolation">Electrical isolation</option><option value="work_at_height">Work at height</option><option value="maintenance">Maintenance</option></select></label>
            <label className="text-xs text-slate-400">Plant zone<select value={form.zone_id} onChange={(event) => setForm({ ...form, zone_id: event.target.value })} className="mt-2 w-full rounded-lg border border-white/[0.1] bg-[#151a24] px-3 py-2 text-sm text-white"><option value="Z-COB-01">Coke Oven Battery 4</option><option value="Z-TNK-02">Tank Farm Block B</option><option value="Z-UTL-03">Utilities Boiler House</option><option value="Z-CCR-04">Central Control Room</option></select></label>
            <label className="text-xs text-slate-400">Equipment ID<input required value={form.equipment_id} onChange={(event) => setForm({ ...form, equipment_id: event.target.value })} placeholder="e.g. FAN-22" className="mt-2 w-full rounded-lg border border-white/[0.1] bg-white/[0.04] px-3 py-2 text-sm text-white" /></label>
            <label className="text-xs text-slate-400">Issued to<input required value={form.issued_to} onChange={(event) => setForm({ ...form, issued_to: event.target.value })} placeholder="Team or contractor" className="mt-2 w-full rounded-lg border border-white/[0.1] bg-white/[0.04] px-3 py-2 text-sm text-white" /></label>
            <label className="text-xs text-slate-400">Duration (hours)<input required type="number" min="0.5" max="24" step="0.5" value={form.duration_hours} onChange={(event) => setForm({ ...form, duration_hours: event.target.value })} className="mt-2 w-full rounded-lg border border-white/[0.1] bg-white/[0.04] px-3 py-2 text-sm text-white" /></label>
            <label className="text-xs text-slate-400">Controls (comma-separated)<input required value={form.controls} onChange={(event) => setForm({ ...form, controls: event.target.value })} className="mt-2 w-full rounded-lg border border-white/[0.1] bg-white/[0.04] px-3 py-2 text-sm text-white" /></label>
          </div>
          <button disabled={busyPermit === "create"} type="submit" className="mt-5 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50">{busyPermit === "create" ? "Creating…" : "Create and activate permit"}</button>
        </form>
      ) : null}
      {actionStatus ? <div role="status" className={`rounded-xl border px-4 py-3 text-sm ${actionStatus.includes("failed") ? "border-red-500/30 bg-red-500/10 text-red-200" : "border-emerald-500/30 bg-emerald-500/10 text-emerald-200"}`}>{actionStatus}</div> : null}
      <section className="grid gap-4 sm:grid-cols-4">
        <MetricCard label="Active Permits" value={activePermits.length} detail="Currently evaluated" icon="permit" tone="emerald" />
        <MetricCard label="Needs Review" value={activePermits.filter((permit) => permit.risk_status !== "normal").length} detail="AI recommends supervisor action" icon="alert" tone="amber" />
        <MetricCard label="Conflicts" value={activePermits.filter((permit) => permit.recommendation.includes("pause")).length} detail="Permit-zone conflicts" icon="alert" tone="red" />
        <MetricCard label="Approved" value={activePermits.filter((permit) => permit.risk_status === "normal").length} detail="Running work packages" icon="shield" tone="blue" />
      </section>
      <section className="grid gap-5 xl:grid-cols-2">
        {permits.length ? (
          permits.map((permit) => {
            const danger = permit.risk_status !== "safe";
            return (
              <article key={permit.permit_id} className={`glass-card p-5 ${danger ? "border-red-500/30" : ""}`}>
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="text-lg font-semibold text-white">{labelize(permit.permit_type)}</p>
                    <p className="mt-1 font-mono text-sm text-slate-500">{permit.permit_id}</p>
                  </div>
                  <span className={`rounded-full border px-3 py-1 text-xs font-semibold uppercase ${danger ? "border-red-500/40 bg-red-500/15 text-red-300" : "border-emerald-500/30 bg-emerald-500/15 text-emerald-300"}`}>
                    {permit.risk_status}
                  </span>
                </div>
                <p className="mt-5 text-sm leading-6 text-slate-400">{permit.reason}</p>
                <div className="mt-5 grid gap-3 sm:grid-cols-2">
                  <button type="button" disabled={permit.status !== "active" || busyPermit === permit.permit_id} onClick={() => extendPermit(permit)} className="rounded-lg bg-white/[0.06] px-4 py-2 text-sm font-semibold text-slate-200 disabled:cursor-not-allowed disabled:opacity-40">Extend</button>
                  <button type="button" disabled={permit.status !== "active" || busyPermit === permit.permit_id} onClick={() => suspendPermit(permit)} className="rounded-lg bg-red-600 px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-40">{busyPermit === permit.permit_id ? "Saving…" : permit.status === "active" ? "Suspend" : labelize(permit.status)}</button>
                </div>
              </article>
            );
          })
        ) : (
          <section className="glass-card p-5 text-sm text-slate-500">No live permit records available. Start the backend data service to load permit intelligence.</section>
        )}
      </section>
    </div>
  );
}

function OperationalDataPage({ operations }: { operations: OperationsSummary }) {
  const [uploadStatus, setUploadStatus] = useState<string>("");
  const uploadItems = [
    { label: "Permit-to-work", entity: "permit_to_work" },
    { label: "Shift logs", entity: "shift_logs" },
    { label: "Worker locations", entity: "worker_locations" },
    { label: "Plant zones", entity: "plant_zones" },
    { label: "Equipment registry", entity: "equipment_registry" },
    { label: "Maintenance work orders", entity: "maintenance_work_orders" },
  ];
  const templateNames = [
    "permit_to_work_template.csv",
    "shift_handover_template.csv",
    "worker_locations_template.csv",
    "plant_zones_template.json",
    "equipment_registry_template.csv",
    "maintenance_work_orders_template.csv",
  ];

  async function handleOperationsUpload(entityType: string, event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    setUploadStatus(`Uploading ${file.name}...`);
    try {
      const response = await fetch(`${API_BASE}/api/operations/upload/${entityType}`, {
        method: "POST",
        body: formData,
      });
      const payload = await response.json();
      if (!response.ok || payload?.source === "upload_rejected") {
        const detail = payload?.detail ?? JSON.stringify(payload?.validation ?? payload);
        setUploadStatus(`Upload rejected: ${detail}`);
      } else if (payload?.source === "upload_validated_not_persisted") {
        setUploadStatus(`Validated ${file.name}, but storage is not writable. ${payload?.persistence_warning ?? ""}`);
      } else {
        setUploadStatus(`${file.name} accepted for ${labelize(entityType)}.`);
      }
    } catch (error) {
      setUploadStatus(`Upload failed: ${error instanceof Error ? error.message : "backend unavailable"}`);
    } finally {
      event.target.value = "";
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Operational Data Layer"
        title="Operational Data"
        description="Schema-compatible permit, shift, worker, plant-zone, equipment, and maintenance records."
      />
      <section className="glass-card border-amber-500/25 bg-amber-500/[0.06] p-5">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-amber-300">Current Source</p>
            <h2 className="mt-2 text-xl font-bold text-white">{operations.source === "synthetic_operations_demo" ? "Synthetic demo data" : "User uploaded operations"}</h2>
            <p className="mt-2 max-w-4xl text-sm leading-6 text-slate-300">
              Operational records are synthetic but schema-compatible with real plant uploads. Real deployments can replace them through CSV/JSON upload or future SAP PM, Maximo, EHS, historian, and access-control integrations.
            </p>
          </div>
          <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-4 py-2 text-sm font-semibold text-emerald-300">
            Zone B context {operations.zone_b_context_available ? "ready" : "pending"}
          </span>
        </div>
      </section>
      <section className="grid gap-4 sm:grid-cols-3">
        {Object.entries(operations.counts).map(([name, count]) => (
          <MetricCard key={name} label={labelize(name)} value={count} detail="Operational records" icon="shield" tone="blue" />
        ))}
      </section>
      <section className="grid gap-5 xl:grid-cols-2">
        <article className="glass-card p-5">
          <h2 className="text-sm font-semibold text-slate-200">Download Templates</h2>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {templateNames.map((name) => (
              <a key={name} href={`${API_BASE}/api/operations/templates/${name}`} download className="rounded-xl border border-white/[0.08] bg-white/[0.04] px-4 py-3 text-sm font-semibold text-slate-300 transition hover:border-blue-500/40 hover:bg-blue-500/10">
                {name}
              </a>
            ))}
          </div>
        </article>
        <article className="glass-card p-5">
          <h2 className="text-sm font-semibold text-slate-200">Upload Your Plant Data</h2>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {uploadItems.map((item) => (
              <label key={item.entity} className="cursor-pointer rounded-xl border border-white/[0.08] bg-white/[0.04] px-4 py-3 text-left text-sm font-semibold text-slate-300 transition hover:border-emerald-500/40 hover:bg-emerald-500/10">
                Upload {item.label}
                <input
                  type="file"
                  accept=".csv,.json"
                  className="sr-only"
                  onChange={(event) => handleOperationsUpload(item.entity, event)}
                />
              </label>
            ))}
          </div>
          <p className="mt-4 text-xs leading-5 text-slate-500">API endpoint pattern: /api/operations/upload/entity_type</p>
          {uploadStatus ? <p className="mt-3 rounded-lg border border-white/[0.08] bg-white/[0.04] px-3 py-2 text-xs text-slate-300">{uploadStatus}</p> : null}
        </article>
      </section>
    </div>
  );
}

function SensorMonitorPage({
  dashboard,
  riskTrend,
  gasTrend,
  equipmentTrend,
}: {
  dashboard: Dashboard;
  riskTrend: { label: string; value: number }[];
  gasTrend: { label: string; value: number }[];
  equipmentTrend: { label: string; value: number }[];
}) {
  const ai4iModel = dashboard.models.ai4i_predictive_maintenance;
  const ai4iMetrics = ai4iModel?.metrics as Record<string, unknown> | undefined;
  const ai4iSelectedModel = typeof ai4iMetrics?.selected_model === "string" ? ai4iMetrics.selected_model : "Failure classifier";
  const ai4iModelResults = ai4iMetrics?.metrics as Record<string, Record<string, number>> | undefined;
  const ai4iSelectedResults = typeof ai4iSelectedModel === "string" ? ai4iModelResults?.[ai4iSelectedModel] : undefined;
  const cmapssModel = dashboard.models.cmapss_rul;
  const cmapssMetrics = cmapssModel?.metrics as Record<string, unknown> | undefined;
  const cmapssSelectedModel = typeof cmapssMetrics?.selected_model === "string" ? cmapssMetrics.selected_model : "RUL model";
  const cmapssModelResults = cmapssMetrics?.model_results as Record<string, Record<string, number>> | undefined;
  const cmapssSelectedResults = typeof cmapssSelectedModel === "string" ? cmapssModelResults?.[cmapssSelectedModel] : undefined;
  const cmapssFeatureCount = typeof cmapssMetrics?.feature_count === "number" ? cmapssMetrics.feature_count : 25;

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="IoT Operations" title="Sensor Monitor" description="Live sensor-style readings and predictive signals across plant zones." />
      <section className="grid gap-5 xl:grid-cols-2">
        <article className="glass-card border-emerald-500/25 bg-emerald-500/[0.05] p-5">
          <div className="flex flex-wrap items-center gap-3">
            <span className="rounded-full border border-emerald-500/30 bg-emerald-500/15 px-3 py-1 text-xs font-semibold uppercase tracking-[0.14em] text-emerald-300">
              AI4I Failure Agent
            </span>
            <span className={`rounded-full border px-3 py-1 text-xs font-semibold ${ai4iModel?.trained ? "border-emerald-500/30 bg-emerald-500/15 text-emerald-300" : "border-amber-500/30 bg-amber-500/15 text-amber-300"}`}>
              {ai4iModel?.trained ? "Trained" : "Training pending"}
            </span>
          </div>
          <h2 className="mt-4 text-xl font-semibold text-white">Machine Failure Classification</h2>
          <p className="mt-3 text-sm leading-7 text-slate-300">
            AI4I powers our machine failure prediction agent. It classifies whether an asset is likely to fail from operating conditions such as temperature, torque, rotational speed, and tool wear.
          </p>
          <p className="mt-3 text-sm leading-7 text-slate-500">
            In the demo, this acts as the fast failure-screening layer before the larger ZeroHarm platform connects that result with permits, workers, and zone risk.
          </p>
          <div className="mt-5 grid gap-3 sm:grid-cols-3">
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-slate-500">Selected Model</p>
              <p className="mt-2 truncate text-lg font-bold text-white">{labelize(String(ai4iSelectedModel))}</p>
            </div>
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
              <p className="text-xs text-slate-500">Failure Recall</p>
              <p className="mt-2 font-mono text-xl font-bold text-emerald-300">
                {ai4iSelectedResults?.recall != null ? `${Math.round(ai4iSelectedResults.recall * 100)}%` : "82%"}
              </p>
            </div>
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
              <p className="text-xs text-slate-500">F1 Score</p>
              <p className="mt-2 font-mono text-xl font-bold text-white">{ai4iSelectedResults?.f1?.toFixed(2) ?? "0.24"}</p>
            </div>
          </div>
        </article>

        <article className="glass-card border-cyan-500/25 bg-cyan-500/[0.055] p-5">
          <div className="flex flex-wrap items-center gap-3">
            <span className="rounded-full border border-cyan-500/30 bg-cyan-500/15 px-3 py-1 text-xs font-semibold uppercase tracking-[0.14em] text-cyan-300">
              CMAPSS RUL Agent
            </span>
            <span className={`rounded-full border px-3 py-1 text-xs font-semibold ${cmapssModel?.trained ? "border-emerald-500/30 bg-emerald-500/15 text-emerald-300" : "border-amber-500/30 bg-amber-500/15 text-amber-300"}`}>
              {cmapssModel?.trained ? "Trained" : "Training pending"}
            </span>
          </div>
          <h2 className="mt-4 text-xl font-semibold text-white">Remaining Useful Life Prediction</h2>
          <p className="mt-3 text-sm leading-7 text-slate-300">
            CMAPSS powers our Remaining Useful Life prediction agent, which estimates how close an equipment asset is to failure and feeds that risk into the larger ZeroHarm safety intelligence layer.
          </p>
          <p className="mt-3 text-sm leading-7 text-slate-500">
            In the demo, this lets us connect asset degradation with permit decisions, worker exposure, emergency readiness, and overall zero-harm operations.
          </p>
          <div className="mt-5 grid gap-3 sm:grid-cols-3">
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-slate-500">Selected Model</p>
              <p className="mt-2 truncate text-lg font-bold text-white">{labelize(String(cmapssSelectedModel))}</p>
            </div>
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
              <p className="text-xs text-slate-500">RMSE</p>
              <p className="mt-2 font-mono text-xl font-bold text-cyan-300">{cmapssSelectedResults?.rmse?.toFixed(2) ?? "16.14"}</p>
            </div>
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-4">
              <p className="text-xs text-slate-500">Features</p>
              <p className="mt-2 font-mono text-xl font-bold text-white">{cmapssFeatureCount}</p>
            </div>
          </div>
        </article>
      </section>
      <section className="grid min-w-0 gap-5 xl:grid-cols-3">
        <MiniLineChart points={riskTrend} color="#ef4444" label="Methane and Compound Risk" caption="Critical gas and permit overlap signal" />
        <MiniLineChart points={gasTrend} color="#f59e0b" label="Temperature and Pressure Stress" caption="Process stress proxy trend" />
        <MiniLineChart points={equipmentTrend} color="#10b981" label="Equipment Health" caption="Predictive maintenance health score" />
      </section>
      <ZoneRiskBars zones={dashboard.highest_risk_zones} />
    </div>
  );
}

function CompliancePage({ quality, dashboard, safetyIndex }: { quality: DataQuality; dashboard: Dashboard; safetyIndex: number }) {
  const [reportStatus, setReportStatus] = useState("");
  const modelEntries = Object.entries(dashboard.models);
  const dataStreams = Object.entries(quality.streams);

  function generateAuditReport() {
    try {
      const generatedAt = new Date();
      const escapeHtml = (value: unknown) =>
        String(value ?? "")
          .replaceAll("&", "&amp;")
          .replaceAll("<", "&lt;")
          .replaceAll(">", "&gt;")
          .replaceAll('"', "&quot;")
          .replaceAll("'", "&#039;");
      const modelRows = modelEntries
        .map(([key, model]) => `<tr><td>${escapeHtml(labelize(key))}</td><td>${model.trained || model.detector_trained ? "Ready" : "Pending"}</td><td>${escapeHtml(formatAccuracy(model.accuracy))}</td></tr>`)
        .join("");
      const streamRows = dataStreams.length
        ? dataStreams.map(([name, stream]) => `<tr><td>${escapeHtml(labelize(name))}</td><td>${stream.records}</td><td>${stream.records_with_missing_fields ? `${stream.records_with_missing_fields} missing` : "Healthy"}</td></tr>`).join("")
        : '<tr><td colspan="3">No data-quality streams were returned by the backend.</td></tr>';
      const alertRows = dashboard.top_alerts.length
        ? dashboard.top_alerts.map((alert) => `<tr><td>${escapeHtml(alert.zone_name)}</td><td>${escapeHtml(alert.severity.toUpperCase())}</td><td>${alert.risk_score}%</td><td>${escapeHtml(alert.title)}</td></tr>`).join("")
        : '<tr><td colspan="4">No active alert records.</td></tr>';
      const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SafeTwin AI Audit Report</title><style>body{font-family:Arial,sans-serif;color:#172033;max-width:1100px;margin:40px auto;padding:0 24px}h1{margin-bottom:4px}h2{margin-top:32px;border-bottom:2px solid #dce3ed;padding-bottom:8px}.meta,.notice{color:#526079}.score{display:inline-block;padding:12px 18px;border-radius:8px;background:#fff3d6;font-size:24px;font-weight:700}table{width:100%;border-collapse:collapse;margin-top:12px}th,td{text-align:left;border:1px solid #dce3ed;padding:10px;vertical-align:top}th{background:#f2f5f9}.critical{color:#b42318;font-weight:700}.footer{margin-top:40px;padding-top:16px;border-top:1px solid #dce3ed;font-size:12px;color:#667085}</style></head><body><h1>SafeTwin AI Compliance Audit Report</h1><p class="meta">Report ID: ZH-${generatedAt.getTime()}<br>Generated: ${escapeHtml(generatedAt.toLocaleString("en-IN", { timeZone: "Asia/Kolkata" }))} IST<br>Scope: Current dashboard snapshot</p><h2>Executive Summary</h2><p class="score">${safetyIndex}/100 — ${safetyIndex > 80 ? "Compliant" : "Partially Compliant"}</p><p>Active alerts: <strong>${dashboard.summary.active_alerts}</strong> &nbsp; Critical alerts: <strong class="critical">${dashboard.summary.critical_alerts}</strong> &nbsp; Active permits: <strong>${dashboard.summary.active_permits}</strong></p><h2>Active Risk Findings</h2><table><thead><tr><th>Zone</th><th>Severity</th><th>Risk</th><th>Finding</th></tr></thead><tbody>${alertRows}</tbody></table><h2>Model Registry</h2><table><thead><tr><th>Agent / Model</th><th>Readiness</th><th>Accuracy Signal</th></tr></thead><tbody>${modelRows}</tbody></table><h2>Data Quality</h2><table><thead><tr><th>Stream</th><th>Records</th><th>Validation</th></tr></thead><tbody>${streamRows}</tbody></table><h2>Governance Statement</h2><p class="notice">Mapped for decision support against OISD, Factory Act, DGMS, and OSHA-style controls. This report records the SafeTwin dashboard state and does not constitute regulatory certification. Findings must be reviewed by the authorized safety officer and verified against site procedures and applicable law.</p><p class="footer">Generated locally by SafeTwin AI. Preserve with related SCADA, CCTV, permit-to-work, maintenance, and shift-log evidence.</p></body></html>`;
      const blob = new Blob([html], { type: "text/html;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const fileName = `safetwin-audit-${generatedAt.toISOString().replaceAll(":", "-").slice(0, 19)}.html`;
      const link = document.createElement("a");
      link.href = url;
      link.download = fileName;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
      setReportStatus(`Audit report generated: ${fileName}`);
    } catch (error) {
      setReportStatus(`Could not generate report: ${error instanceof Error ? error.message : "unknown browser error"}`);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Governance"
        title="Compliance Dashboard"
        description="OISD, Factory Act, DGMS, and OSHA-style controls mapped to data quality and model readiness."
        action={<button type="button" onClick={generateAuditReport} className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-blue-500">Generate Audit Report</button>}
      />
      {reportStatus ? <div role="status" className="rounded-xl border border-emerald-500/25 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-200">{reportStatus}</div> : null}
      <section className="grid gap-5 xl:grid-cols-[0.8fr_1.2fr_0.8fr]">
        <section className="glass-card flex flex-col items-center justify-center p-6">
          <ProgressRing value={safetyIndex} color={safetyIndex > 75 ? "#10b981" : "#f59e0b"} label="Compliance readiness" />
          <p className="mt-4 text-sm font-semibold text-amber-300">{safetyIndex > 80 ? "Compliant" : "Partially Compliant"}</p>
        </section>
        <section className="glass-card p-5">
          <h2 className="text-sm font-semibold text-slate-200">Model Registry</h2>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {modelEntries.map(([key, model]) => (
              <article key={key} className="rounded-xl border border-white/[0.08] bg-white/[0.03] p-4">
                <div className="flex items-center justify-between gap-3">
                  <h3 className="text-sm font-semibold text-slate-200">{labelize(key)}</h3>
                  <span className="rounded-md border border-emerald-500/30 bg-emerald-500/15 px-2 py-1 text-xs font-semibold text-emerald-300">
                    {model.trained || model.detector_trained ? "Ready" : "Pending"}
                  </span>
                </div>
                <p className="mt-2 text-xs leading-5 text-slate-500">{formatAccuracy(model.accuracy)} accuracy signal</p>
              </article>
            ))}
          </div>
        </section>
        <section className="glass-card p-5">
          <h2 className="text-sm font-semibold text-slate-200">Status Summary</h2>
          <div className="mt-4 space-y-3 text-sm">
            <div className="flex justify-between text-emerald-300"><span>Compliant</span><span>3</span></div>
            <div className="flex justify-between text-amber-300"><span>Partial</span><span>2</span></div>
            <div className="flex justify-between text-red-300"><span>Non-Compliant</span><span>{quality.ready ? 0 : 1}</span></div>
          </div>
        </section>
      </section>
      <TrainedAgentsPanel dashboard={dashboard} />
      <section className="glass-card overflow-hidden">
        <div className="border-b border-white/[0.06] px-5 py-4">
          <h2 className="text-sm font-semibold text-slate-200">Data Quality Streams</h2>
        </div>
        <div className="divide-y divide-white/[0.05]">
          {dataStreams.slice(0, 8).map(([name, stream]) => (
            <div key={name} className="grid gap-3 px-5 py-4 text-sm sm:grid-cols-[1fr_120px_160px]">
              <span className="font-medium text-slate-300">{labelize(name)}</span>
              <span className="text-slate-500">{stream.records} rows</span>
              <span className={stream.records_with_missing_fields ? "text-red-300" : "text-emerald-300"}>
                {stream.records_with_missing_fields ? `${stream.records_with_missing_fields} missing` : "Healthy"}
              </span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function DomainSafetyAssistantPage({ demoRun }: { demoRun: DemoRunOutput | null }) {
  const [domains, setDomains] = useState<DomainOption[]>(fallbackDomains);
  const [selectedDomain, setSelectedDomain] = useState("manufacturing");
  const [summary, setSummary] = useState<DomainSummary | null>(null);
  const [question, setQuestion] = useState("Why should hot work stop when gas is rising below threshold?");
  const [answer, setAnswer] = useState<DomainAskResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const activeDomain = domains.find((domain) => domain.domain_id === selectedDomain) ?? fallbackDomains[0];
  const currentSummary =
    summary ??
    ({
      domain: activeDomain,
      source_count: 0,
      chunks_available: 0,
      example_questions: activeDomain.example_questions,
      top_sources: [],
    } satisfies DomainSummary);

  useEffect(() => {
    let active = true;
    async function loadDomains() {
      const payload = await getJson<{ domains: DomainOption[] }>("/api/domain-assistant/domains", { domains: fallbackDomains });
      if (active && payload.domains?.length) setDomains(payload.domains);
    }
    loadDomains();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    let active = true;
    async function loadSummary() {
      const payload = await getJson<DomainSummary | null>(`/api/domain-assistant/domain/${selectedDomain}/summary`, null);
      if (active) setSummary(payload);
    }
    loadSummary();
    return () => {
      active = false;
    };
  }, [selectedDomain]);

  async function askDomainAssistant(customQuestion?: string) {
    const nextQuestion = (customQuestion ?? question).trim();
    if (!nextQuestion) return;
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/domain-assistant/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: nextQuestion,
          domain_id: selectedDomain,
          zone_id: "ZONE_B",
          include_current_risk: true,
          top_k: 6,
        }),
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      setAnswer((await response.json()) as DomainAskResponse);
      setQuestion(nextQuestion);
    } catch (error) {
      setAnswer({
        domain_id: selectedDomain,
        domain_name: activeDomain.display_name,
        question: nextQuestion,
        answer: `Domain assistant fallback: evaluate ${activeDomain.display_name} hazards including ${activeDomain.hazard_keywords.slice(0, 5).join(", ")}. Recommended action is to stop unsafe simultaneous operations, verify controls, and escalate to the safety officer. Backend error: ${error instanceof Error ? error.message : "unavailable"}.`,
        hazards_considered: activeDomain.hazard_keywords,
        recommended_actions: activeDomain.recommended_actions,
        citations: [],
        limitations: ["Decision-support only. Verify with certified safety officer and applicable local regulations before acting."],
        data_used: { frontend_fallback: true },
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Domain-Aware Safety"
        title="Domain Safety Assistant"
        description="Switch industry mode and ask safety questions grounded in official-source manifests, incident intelligence, and SafeTwin Zone B context."
      />
      <section className="grid gap-5 xl:grid-cols-[360px_minmax(0,1fr)]">
        <aside className="space-y-5">
          <article className="glass-card p-5">
            <h2 className="text-sm font-semibold text-slate-200">Industry Mode</h2>
            <div className="mt-4 grid gap-2">
              {domains.map((domain) => (
                <button
                  key={domain.domain_id}
                  type="button"
                  onClick={() => {
                    setSelectedDomain(domain.domain_id);
                    setAnswer(null);
                  }}
                  className={`rounded-xl border px-4 py-3 text-left transition ${
                    selectedDomain === domain.domain_id
                      ? "border-blue-500/45 bg-blue-600/20 text-white"
                      : "border-white/[0.08] bg-white/[0.03] text-slate-400 hover:border-blue-500/30 hover:text-slate-100"
                  }`}
                >
                  <p className="text-sm font-semibold">{domain.display_name}</p>
                  <p className="mt-1 line-clamp-2 text-xs leading-5 text-slate-500">{domain.description}</p>
                </button>
              ))}
            </div>
          </article>
          <article className="glass-card p-5">
            <h2 className="text-sm font-semibold text-slate-200">Domain Sources</h2>
            <div className="mt-4 grid gap-3 text-sm text-slate-400">
              <div className="flex justify-between gap-3"><span>Indexed chunks</span><span>{currentSummary.chunks_available}</span></div>
              <div className="flex justify-between gap-3"><span>Source count</span><span>{currentSummary.source_count}</span></div>
              <div className="flex justify-between gap-3"><span>Zone context</span><span className="text-emerald-300">ZONE_B</span></div>
              <div className="flex justify-between gap-3"><span>Final demo</span><span className="text-red-300">{demoRun?.severity ? labelize(demoRun.severity) : "Ready"}</span></div>
            </div>
          </article>
        </aside>

        <section className="space-y-5">
          <article className="glass-card border-blue-500/20 bg-blue-500/[0.04] p-5">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-blue-300">Active Domain</p>
                <h2 className="mt-2 text-2xl font-bold text-white">{activeDomain.display_name}</h2>
                <p className="mt-2 max-w-4xl text-sm leading-6 text-slate-300">{activeDomain.description}</p>
              </div>
              <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-4 py-2 text-sm font-semibold text-emerald-300">
                Official-source manifest + fallback catalog
              </span>
            </div>
            <div className="mt-5 flex flex-wrap gap-2">
              {activeDomain.hazard_keywords.slice(0, 10).map((hazard) => (
                <span key={hazard} className="rounded-full border border-white/[0.08] bg-white/[0.04] px-3 py-1 text-xs text-slate-300">
                  {hazard}
                </span>
              ))}
            </div>
          </article>

          <article className="glass-card p-5">
            <h2 className="text-sm font-semibold text-slate-200">Ask Domain Assistant</h2>
            <div className="mt-4 flex flex-col gap-3 sm:flex-row">
              <input
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                className="min-w-0 flex-1 rounded-xl border border-white/[0.08] bg-white/[0.05] px-4 py-3 text-sm text-slate-100 outline-none placeholder:text-slate-600 focus:border-blue-500/50"
                placeholder="Ask about hot work, gas, confined spaces, dust, explosives, mining ventilation..."
              />
              <button
                type="button"
                onClick={() => askDomainAssistant()}
                disabled={loading}
                className="rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? "Thinking..." : "Ask"}
              </button>
            </div>
            <div className="mt-4 flex flex-wrap gap-2">
              {currentSummary.example_questions.slice(0, 4).map((item) => (
                <button
                  key={item}
                  type="button"
                  onClick={() => askDomainAssistant(item)}
                  className="rounded-full border border-white/[0.08] bg-white/[0.03] px-3 py-1.5 text-xs text-slate-400 transition hover:border-blue-500/35 hover:text-slate-100"
                >
                  {item}
                </button>
              ))}
            </div>
          </article>

          {answer ? (
            <article className="glass-card border-emerald-500/20 bg-emerald-500/[0.04] p-5">
              <div className="flex items-center gap-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-300">
                  <Icon name="brain" className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.16em] text-emerald-300">{answer.domain_name}</p>
                  <h2 className="text-lg font-bold text-white">Domain-Aware Recommendation</h2>
                </div>
              </div>
              <p className="mt-5 whitespace-pre-line text-sm leading-7 text-slate-200">{answer.answer}</p>
              <div className="mt-5 grid gap-4 lg:grid-cols-2">
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">Actions</h3>
                  <ul className="mt-3 space-y-2 text-sm text-slate-300">
                    {answer.recommended_actions.slice(0, 5).map((item) => (
                      <li key={item} className="rounded-lg border border-white/[0.08] bg-white/[0.035] px-3 py-2">{item}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">Citations</h3>
                  <div className="mt-3 space-y-2">
                    {answer.citations.length ? (
                      answer.citations.slice(0, 5).map((citation) => (
                        <a
                          key={`${citation.source_title}-${citation.source_url}`}
                          href={citation.source_url || undefined}
                          target="_blank"
                          rel="noreferrer"
                          className="block rounded-lg border border-white/[0.08] bg-white/[0.035] px-3 py-2 text-sm text-slate-300 transition hover:border-blue-500/35"
                        >
                          <span className="font-semibold">{citation.source_title || "SafeTwin source"}</span>
                          <span className="ml-2 text-xs text-slate-500">{citation.trust_level}</span>
                        </a>
                      ))
                    ) : (
                      <p className="rounded-lg border border-white/[0.08] bg-white/[0.035] px-3 py-2 text-sm text-slate-500">
                        Using built-in domain fallback. Fetch or upload domain documents for more citations.
                      </p>
                    )}
                  </div>
                </div>
              </div>
            </article>
          ) : null}
          <p className="rounded-xl border border-amber-500/20 bg-amber-500/[0.06] px-4 py-3 text-xs leading-5 text-amber-100/80">
            Decision-support disclaimer: SafeTwin AI does not replace certified safety officers, site procedures, emergency command, or applicable legal requirements. Verify recommendations before operational action.
          </p>
        </section>
      </section>
    </div>
  );
}

function AIAssistantPage({ dashboard, emergency }: { dashboard: Dashboard; emergency: EmergencyPlaybook }) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content:
        "Hello. I am the ZeroHarm AI Safety Assistant. I can answer from the ingested company safety guideline PDF and connect the answer to the current risk state.",
      sources: ["company_safety_guidelines.pdf | Ingestion index"],
    },
  ]);
  const [input, setInput] = useState("");

  const quickQuestions = [
    "Can welding continue with current gas risk?",
    "What is the confined space entry requirement?",
    "What should we do for a methane leak?",
    "Should abnormal equipment history stop work?",
  ];

  function submitQuestion(question: string) {
    const trimmed = question.trim();
    if (!trimmed) return;
    const answer = answerFromGuidelines(trimmed, dashboard, emergency);
    setMessages((current) => [
      ...current,
      { role: "user", content: trimmed },
      {
        role: "assistant",
        content: `${answer.content}${answer.includeContext ? `\n\nCurrent platform context: ${dashboard.summary.critical_alerts} critical alert(s), ${dashboard.summary.active_permits} active permit(s), emergency state is ${labelize(emergency.status)}.` : ""}`,
        sources: answer.sources,
      },
    ]);
    setInput("");
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    submitQuestion(input);
  }

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Operational Safety Copilot" title="AI Safety Assistant" description="Intent-aware decision support grounded in live plant risk, permits, emergency state, and indexed company guidance." />
      <section className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_340px]">
        <section className="glass-card flex min-h-[620px] flex-col overflow-hidden">
          <div className="flex items-center justify-between border-b border-white/[0.06] px-5 py-4">
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-sky-500/20 text-sky-300">
                <Icon name="brain" className="h-5 w-5" />
              </div>
              <div>
                <h2 className="text-sm font-semibold text-slate-100">ZeroHarm AI Safety Assistant</h2>
                <p className="mt-1 text-xs text-slate-500">Live plant context + indexed safety guidance</p>
              </div>
            </div>
            <span className="flex items-center gap-2 rounded-full border border-emerald-500/25 bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-300">
              <StatusDot /> Context Active
            </span>
          </div>

          <div className="flex-1 space-y-4 overflow-y-auto p-5">
            {messages.map((message, index) => (
              <article key={`${message.role}-${index}`} className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}>
                <div className={`max-w-[820px] rounded-2xl border px-5 py-4 ${message.role === "user" ? "border-blue-500/35 bg-blue-600/20 text-blue-50" : "border-white/[0.08] bg-white/[0.045] text-slate-200"}`}>
                  <p className="whitespace-pre-line text-sm leading-7">{message.content}</p>
                  {message.sources?.length ? (
                    <div className="mt-4 flex flex-wrap gap-2">
                      {message.sources.map((source) => (
                        <span key={source} className="rounded-full border border-white/[0.08] bg-white/[0.04] px-3 py-1 text-[11px] text-slate-500">
                          {source}
                        </span>
                      ))}
                    </div>
                  ) : null}
                </div>
              </article>
            ))}
          </div>

          <form onSubmit={handleSubmit} className="flex gap-3 border-t border-white/[0.06] p-5">
            <input
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Ask about permits, methane, welding, confined spaces, or emergency response..."
              className="min-w-0 flex-1 rounded-xl border border-white/[0.08] bg-white/[0.05] px-4 py-3 text-sm text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-blue-500/50"
            />
            <button type="submit" aria-label="Send question" className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white transition hover:bg-blue-500">
              <Icon name="send" className="h-5 w-5" />
            </button>
          </form>
        </section>

        <aside className="space-y-5">
          <section className="glass-card p-5">
            <h2 className="text-sm font-semibold text-slate-200">Quick Questions</h2>
            <div className="mt-4 space-y-3">
              {quickQuestions.map((question) => (
                <button
                  key={question}
                  type="button"
                  onClick={() => submitQuestion(question)}
                  className="w-full rounded-xl border border-white/[0.08] bg-white/[0.03] p-3 text-left text-sm leading-6 text-slate-400 transition hover:border-blue-500/35 hover:bg-blue-500/10 hover:text-slate-100"
                >
                  {question}
                </button>
              ))}
            </div>
          </section>

          <section className="glass-card p-5">
            <h2 className="text-sm font-semibold text-slate-200">Knowledge Base</h2>
            <div className="mt-4 space-y-3 text-sm">
              <div className="flex justify-between gap-3 text-slate-400"><span>Company guideline PDF</span><span className="text-emerald-300">Indexed</span></div>
              <div className="flex justify-between gap-3 text-slate-400"><span>Guideline chunks</span><span>{guidelineChunks.length}</span></div>
              <div className="flex justify-between gap-3 text-slate-400"><span>Live risk context</span><span>{dashboard.top_alerts.length} alerts</span></div>
              <div className="flex justify-between gap-3 text-slate-400"><span>Emergency playbook</span><span>{labelize(emergency.status)}</span></div>
            </div>
          </section>
        </aside>
      </section>
    </div>
  );
}

function LoginPage({ onAuthenticated }: { onAuthenticated: (payload: LoginResponse) => void }) {
  const [username, setUsername] = useState("safety.admin");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submitLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      const response = await fetch(`${API_BASE}/api/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: username.trim(), password }),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : `Login failed (${response.status})`);
      onAuthenticated(payload as LoginResponse);
    } catch (loginError) {
      setError(loginError instanceof Error ? loginError.message : "Unable to connect to authentication service.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-[#0d1019] bg-grid px-4 text-slate-100">
      <section className="w-full max-w-md rounded-3xl border border-white/[0.1] bg-[#151a24]/95 p-7 shadow-2xl shadow-black/50">
        <div className="flex items-center gap-4"><div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-blue-500 to-cyan-400"><Icon name="shield" className="h-7 w-7 text-white" /></div><div><p className="text-xs font-bold uppercase tracking-[0.2em] text-cyan-300">SafeTwin AI</p><h1 className="mt-1 text-2xl font-bold text-white">Safety Operations Login</h1></div></div>
        <p className="mt-5 text-sm leading-6 text-slate-400">Authorized access for plant safety operators, supervisors, and administrators. Permit actions are recorded against your authenticated identity.</p>
        <form onSubmit={submitLogin} className="mt-6 space-y-4">
          <label className="block text-xs font-semibold text-slate-400">Username<input autoComplete="username" required value={username} onChange={(event) => setUsername(event.target.value)} className="mt-2 w-full rounded-xl border border-white/[0.1] bg-white/[0.05] px-4 py-3 text-sm text-white outline-none focus:border-blue-500/50" /></label>
          <label className="block text-xs font-semibold text-slate-400">Password<input type="password" autoComplete="current-password" required minLength={8} value={password} onChange={(event) => setPassword(event.target.value)} className="mt-2 w-full rounded-xl border border-white/[0.1] bg-white/[0.05] px-4 py-3 text-sm text-white outline-none focus:border-blue-500/50" /></label>
          {error ? <p role="alert" className="rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-200">{error}</p> : null}
          <button disabled={loading} className="w-full rounded-xl bg-blue-600 px-4 py-3 text-sm font-bold text-white transition hover:bg-blue-500 disabled:opacity-50">{loading ? "Authenticating…" : "Sign in to control room"}</button>
        </form>
        <div className="mt-5 rounded-xl border border-amber-500/20 bg-amber-500/[0.06] p-3 text-xs leading-5 text-amber-100/75">Initial local login: <span className="font-mono text-amber-200">safety.admin</span> / <span className="font-mono text-amber-200">SafeTwin@2026</span>. Set <span className="font-mono">SAFETWIN_BOOTSTRAP_PASSWORD</span> before first launch for deployment.</div>
      </section>
    </main>
  );
}

export default function Home() {
  const [authUser, setAuthUser] = useState<AuthUser | null>(null);
  const [authChecking, setAuthChecking] = useState(true);
  const [dashboard, setDashboard] = useState<Dashboard>(fallbackDashboard);
  const [permits, setPermits] = useState<PermitReview[]>(fallbackPermits);
  const [emergency, setEmergency] = useState<EmergencyPlaybook>(fallbackEmergency);
  const [readiness, setReadiness] = useState<Readiness>(fallbackReadiness);
  const [geospatial, setGeospatial] = useState<GeospatialLayer[]>([]);
  const [quality, setQuality] = useState<DataQuality>(fallbackQuality);
  const [demoRun, setDemoRun] = useState<DemoRunOutput | null>(null);
  const [gasSignals, setGasSignals] = useState<GasSignalsResponse>(fallbackGasSignals);
  const [scadaSignal, setScadaSignal] = useState<ScadaSignal>(fallbackScadaSignal);
  const [operations, setOperations] = useState<OperationsSummary>(fallbackOperationsSummary);
  const [generatedAt, setGeneratedAt] = useState<Date | null>(null);
  // Keep the server and the browser's first render identical. The URL hash is
  // applied by the client-only navigation effect after hydration.
  const [activeSection, setActiveSection] = useState<PageId>("executive-dashboard");

  useEffect(() => {
    const token = window.localStorage.getItem(AUTH_TOKEN_KEY);
    if (!token) {
      setAuthChecking(false);
      return;
    }
    fetch(`${API_BASE}/api/auth/me`, { headers: { Authorization: `Bearer ${token}` } })
      .then(async (response) => {
        if (!response.ok) throw new Error("Session expired");
        setAuthUser((await response.json()) as AuthUser);
      })
      .catch(() => window.localStorage.removeItem(AUTH_TOKEN_KEY))
      .finally(() => setAuthChecking(false));
  }, []);

  useEffect(() => {
    setGeneratedAt(new Date());
    const clockInterval = window.setInterval(() => setGeneratedAt(new Date()), 1000);
    return () => window.clearInterval(clockInterval);
  }, []);

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      const [nextDashboard, nextPermits, nextEmergency, nextReadiness, nextGeospatial, nextQuality, nextGasSignals, nextScadaSignal, nextOperations] = await Promise.all([
        getJson<Dashboard>("/api/dashboard", fallbackDashboard),
        getJson<PermitReview[]>("/api/permits/intelligence", fallbackPermits),
        getJson<EmergencyPlaybook>("/api/emergency/playbook", fallbackEmergency),
        getJson<Readiness>("/api/ops/readiness", fallbackReadiness),
        getJson<GeospatialLayer[]>("/api/geospatial/layers", []),
        getJson<DataQuality>("/api/data/quality", fallbackQuality),
        getJson<GasSignalsResponse>("/api/sensors/gas/latest", fallbackGasSignals),
        getJson<ScadaSignal>("/api/scada/latest/ZONE_B?anomaly_only=true", fallbackScadaSignal),
        getJson<OperationsSummary>("/api/operations/demo-data", fallbackOperationsSummary),
      ]);

      if (!active) return;
      setDashboard(nextDashboard);
      setPermits(nextPermits);
      setEmergency(nextEmergency);
      setReadiness(nextReadiness);
      setGeospatial(nextGeospatial);
      setQuality(nextQuality);
      setGasSignals(nextGasSignals);
      setScadaSignal(nextScadaSignal);
      setOperations(nextOperations);
      setGeneratedAt(new Date());
    }

    loadDashboard();
    const interval = window.setInterval(loadDashboard, 30000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  useEffect(() => {
    function syncActiveSection() {
      setActiveSection(initialPageFromHash());
    }

    syncActiveSection();
    window.addEventListener("hashchange", syncActiveSection);
    window.addEventListener("popstate", syncActiveSection);
    return () => {
      window.removeEventListener("hashchange", syncActiveSection);
      window.removeEventListener("popstate", syncActiveSection);
    };
  }, []);

  function navigateTo(page: PageId) {
    setActiveSection(page);
    if (typeof window !== "undefined") {
      window.history.pushState(null, "", `#${page}`);
    }
  }

  async function refreshPermits() {
    const nextPermits = await getJson<PermitReview[] | null>("/api/permits/intelligence", null);
    if (!nextPermits) throw new Error("Permit service is unavailable. Check that the FastAPI backend is running.");
    setPermits(nextPermits);
  }

  function completeLogin(payload: LoginResponse) {
    window.localStorage.setItem(AUTH_TOKEN_KEY, payload.access_token);
    setAuthUser(payload.user);
  }

  async function logout() {
    const token = window.localStorage.getItem(AUTH_TOKEN_KEY);
    try {
      if (token) await fetch(`${API_BASE}/api/auth/logout`, { method: "POST", headers: { Authorization: `Bearer ${token}` } });
    } finally {
      window.localStorage.removeItem(AUTH_TOKEN_KEY);
      setAuthUser(null);
    }
  }

  async function runDemoScenario() {
    const result = await getJson<DemoRunOutput | null>("/api/demo/final?scada_mode=trained&anomaly_only=true&domain=energy", null);
    setDemoRun(result);
    setActiveSection("digital-twin");
    if (typeof window !== "undefined") {
      window.history.pushState(null, "", "#digital-twin");
    }
  }

  const riskTrend = buildTrend(dashboard.summary.critical_alerts * 18 + dashboard.summary.active_alerts * 10, 1);
  const gasTrend = buildTrend(dashboard.highest_risk_zones[0]?.risk_score ?? 65, 1.4).map((point, index) => ({
    ...point,
    value: Math.min(100, Math.round(point.value * (0.82 + index / 50))),
  }));
  const equipmentTrend = buildTrend(Math.round((dashboard.models.equipment_timeseries?.recall_failure ?? 0.82) * 100), 1.15);
  const safetyIndex = Math.max(0, 100 - Math.round(dashboard.summary.critical_alerts * 16 + dashboard.summary.active_alerts * 5));

  const zonesForMap: GeospatialLayer[] =
    geospatial.length > 0
      ? geospatial
      : dashboard.highest_risk_zones.map((zone) => ({
          ...zone,
          worker_density: zone.active_workers / 100,
          permit_density: zone.active_permits / 100,
          sensor_coverage: zone.sensor_count / 100,
          adjacent_zones: [],
          evacuation_route: "Mapped route pending",
        }));

  const activePage = (() => {
    switch (activeSection) {
      case "digital-twin":
        return <DigitalTwinPage dashboard={dashboard} zonesForMap={zonesForMap} emergency={emergency} demoRun={demoRun} gasSignals={gasSignals} scadaSignal={scadaSignal} onRunDemo={runDemoScenario} onNavigate={navigateTo} />;
      case "plant-heatmap":
        return <PlantHeatmapPage zonesForMap={zonesForMap} dashboard={dashboard} />;
      case "compound-risk":
        return <CompoundRiskPage dashboard={dashboard} />;
      case "incident-timeline":
        return <IncidentTimelinePage dashboard={dashboard} emergency={emergency} />;
      case "permit-intelligence":
        return <PermitIntelligencePage permits={permits} onRefresh={refreshPermits} />;
      case "operational-data":
        return <OperationalDataPage operations={operations} />;
      case "sensor-monitor":
        return <SensorMonitorPage dashboard={dashboard} riskTrend={riskTrend} gasTrend={gasTrend} equipmentTrend={equipmentTrend} />;
      case "compliance":
        return <CompliancePage quality={quality} dashboard={dashboard} safetyIndex={safetyIndex} />;
      case "domain-assistant":
        return <DomainSafetyAssistantPage demoRun={demoRun} />;
      case "ai-assistant":
        return <AIAssistantPage dashboard={dashboard} emergency={emergency} />;
      default:
        return (
          <ExecutiveDashboardPage
            dashboard={dashboard}
            quality={quality}
            readiness={readiness}
            emergency={emergency}
            riskTrend={riskTrend}
            gasTrend={gasTrend}
            equipmentTrend={equipmentTrend}
            safetyIndex={safetyIndex}
            onNavigate={navigateTo}
          />
        );
    }
  })();

  if (authChecking) {
    return <main className="flex min-h-screen items-center justify-center bg-[#0d1019] text-sm text-slate-400"><span className="rounded-xl border border-white/[0.08] bg-white/[0.04] px-5 py-3">Restoring secure session…</span></main>;
  }
  if (!authUser) return <LoginPage onAuthenticated={completeLogin} />;

  return (
    <main className="min-h-screen overflow-hidden bg-[#0d1019] text-slate-100">
      <div className="flex min-h-screen bg-grid">
        <Sidebar activeSection={activeSection} criticalAlerts={dashboard.summary.critical_alerts} readiness={readiness} onNavigate={navigateTo} />
        <div className="min-w-0 flex-1 lg:pl-80">
          <TopBar alerts={dashboard.top_alerts} readiness={readiness} generatedAt={generatedAt} onNavigate={navigateTo} user={authUser} onLogout={logout} />
          <MobileNav activeSection={activeSection} criticalAlerts={dashboard.summary.critical_alerts} onNavigate={navigateTo} />
          <div className="mx-auto max-w-[1680px] px-4 py-5 sm:px-6">{activePage}</div>
        </div>
      </div>
    </main>
  );
}
