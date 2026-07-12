from __future__ import annotations

from typing import Any


DOMAINS: dict[str, dict[str, Any]] = {
    "defense": {
        "domain_id": "defense",
        "display_name": "Defense / Explosives Industry",
        "description": "Explosives, ammunition, pyrotechnics, energetic materials, and magazine safety.",
        "hazard_keywords": [
            "explosives",
            "ammunition storage",
            "pyrotechnics",
            "blast overpressure",
            "static ignition",
            "incompatible storage",
            "rocket fuel",
            "energetic materials",
            "accidental detonation",
            "unsafe magazine storage",
        ],
        "critical_risk_patterns": [
            "explosives + ignition/static/unauthorized personnel",
            "incompatible energetic materials in storage",
            "blast zone occupancy during handling or maintenance",
        ],
        "recommended_actions": [
            "Establish exclusion zones and remove non-essential personnel.",
            "Verify bonding, grounding, storage compatibility, and ignition-source controls.",
            "Escalate to explosives safety officer before continuing work.",
        ],
        "required_controls": ["exclusion zone", "static control", "magazine separation", "authorized personnel", "ignition control"],
        "example_questions": [
            "What conditions increase explosives storage risk?",
            "Why is static ignition dangerous in explosives handling?",
            "What should be checked before magazine maintenance?",
        ],
        "source_groups": ["ATF Explosives", "OSHA PSM", "CSB Investigations"],
        "default_compound_rules": ["explosive hazard + ignition source + worker presence = critical"],
    },
    "energy": {
        "domain_id": "energy",
        "display_name": "Energy / Oil & Gas / Power",
        "description": "Refineries, pipelines, tanks, offshore platforms, power assets, hydrocarbon gas, and pressure systems.",
        "hazard_keywords": [
            "refinery explosion",
            "hydrocarbon gas leak",
            "pipeline rupture",
            "tank fire",
            "hot work near flammable gas",
            "pressure system failure",
            "offshore platform fire",
            "hydrogen sulfide release",
            "nuclear/radiation",
            "dam failure",
            "turbine failure",
        ],
        "critical_risk_patterns": [
            "rising flammable gas + hot work + worker presence",
            "pressure anomaly + degraded ventilation + active maintenance",
            "hydrocarbon release + ignition source + occupied zone",
        ],
        "recommended_actions": [
            "Pause hot work and verify gas testing before restart.",
            "Remove workers from the affected zone.",
            "Inspect ventilation, isolation, and pressure-system condition.",
        ],
        "required_controls": ["gas testing", "permit suspension", "ignition control", "ventilation", "isolation", "evacuation"],
        "example_questions": [
            "Why is hot work risky near rising gas?",
            "What historical incident patterns resemble this Zone B condition?",
            "What should be checked before continuing PTW-1029?",
        ],
        "source_groups": ["OSHA Oil and Gas", "OSHA PSM", "EPA RMP", "CSB Investigations"],
        "default_compound_rules": ["gas rising + hot work + degraded ventilation + workers = critical"],
    },
    "food": {
        "domain_id": "food",
        "display_name": "Food / Beverage / Grain Processing",
        "description": "Grain handling, combustible dust, ammonia refrigeration, cold rooms, boilers, and food-processing fire risk.",
        "hazard_keywords": [
            "grain dust explosion",
            "flour/sugar dust explosion",
            "ammonia refrigeration leak",
            "liquid nitrogen asphyxiation",
            "locked exits",
            "engulfment in grain bins",
            "boiler explosion",
            "confined processing area fire",
            "fumigant exposure",
        ],
        "critical_risk_patterns": [
            "combustible dust + ignition source + enclosed area",
            "ammonia leak + worker exposure + poor ventilation",
            "grain bin entry + engulfment risk + missing standby controls",
        ],
        "recommended_actions": [
            "Control ignition sources and housekeeping for combustible dust.",
            "Evacuate and ventilate during ammonia or nitrogen release.",
            "Use confined-space and engulfment controls before bin entry.",
        ],
        "required_controls": ["dust housekeeping", "explosion protection", "ammonia detection", "ventilation", "rescue standby"],
        "example_questions": [
            "Why are grain dust explosions dangerous?",
            "What controls reduce ammonia refrigeration risk?",
            "What should be checked before grain bin entry?",
        ],
        "source_groups": ["OSHA Grain Handling", "OSHA Combustible Dust", "EPA RMP", "CSB Investigations"],
        "default_compound_rules": ["dust/ammonia hazard + worker exposure + ignition or ventilation failure = critical"],
    },
    "manufacturing": {
        "domain_id": "manufacturing",
        "display_name": "Manufacturing / Chemical / Steel",
        "description": "Chemical leaks, steel and factory operations, pressure vessels, boilers, LOTO, PPE, confined spaces, and hot work.",
        "hazard_keywords": [
            "chemical leak",
            "toxic gas",
            "pressure vessel failure",
            "boiler explosion",
            "molten metal",
            "structural collapse",
            "machinery guarding",
            "lockout/tagout failure",
            "confined space",
            "hot work",
            "factory fire",
        ],
        "critical_risk_patterns": [
            "chemical release + hot work + worker presence",
            "maintenance without isolation + energy source + worker exposure",
            "confined space + gas/oxygen abnormality + entry activity",
        ],
        "recommended_actions": [
            "Stop work where chemical/gas trends and permits overlap.",
            "Verify lockout/tagout, isolation, PPE, and confined-space controls.",
            "Escalate abnormal process or equipment signals to area supervision.",
        ],
        "required_controls": ["LOTO", "PPE", "gas testing", "machine guarding", "confined-space permit", "hot-work control"],
        "example_questions": [
            "Why is lockout/tagout important during maintenance?",
            "What makes a chemical release risk escalate?",
            "Should hot work continue when ventilation is degraded?",
        ],
        "source_groups": ["OSHA PSM", "OSHA LOTO", "OSHA Confined Spaces", "OSHA PPE", "CSB Investigations"],
        "default_compound_rules": ["chemical/process anomaly + hot work + workers + degraded equipment = critical"],
    },
    "mining": {
        "domain_id": "mining",
        "display_name": "Mining / Underground Operations",
        "description": "Underground mining, methane, coal dust, ventilation, ground control, flooding, fire, toxic gases, and respiratory hazards.",
        "hazard_keywords": [
            "methane explosion",
            "coal dust explosion",
            "poor ventilation",
            "roof collapse",
            "mine fire",
            "toxic gases",
            "flooding",
            "tailings dam failure",
            "ground fall",
            "machinery struck-by",
            "respiratory hazards",
        ],
        "critical_risk_patterns": [
            "methane/CO + poor ventilation + underground workers",
            "ground instability + worker presence + equipment movement",
            "mine fire or toxic gas + limited evacuation path",
        ],
        "recommended_actions": [
            "Withdraw workers from affected entries when gas or ventilation is abnormal.",
            "Verify ventilation, methane monitoring, roof-control, and escape routes.",
            "Escalate to mine supervisor and follow emergency response plan.",
        ],
        "required_controls": ["ventilation", "gas monitoring", "roof control", "withdrawal protocol", "respiratory protection"],
        "example_questions": [
            "What makes methane plus ventilation failure dangerous?",
            "What should a mine supervisor check during gas buildup?",
            "How do roof fall and worker exposure combine?",
        ],
        "source_groups": ["NIOSH Mining", "MSHA Safety Materials"],
        "default_compound_rules": ["methane/CO + ventilation failure + worker underground = critical"],
    },
    "chemical_other": {
        "domain_id": "chemical_other",
        "display_name": "Chemical / Other Industrial",
        "description": "Major accident hazards including ammonium nitrate, chlorine, toxic gas, runaway reaction, fertilizer, tank overflow, and transboundary impacts.",
        "hazard_keywords": [
            "ammonium nitrate explosion",
            "chlorine leak",
            "toxic gas release",
            "dioxin release",
            "mercury poisoning",
            "runaway reaction",
            "fertilizer plant explosion",
            "tank overflow",
            "incompatible chemical mixing",
            "major accident hazard",
            "transboundary effects",
        ],
        "critical_risk_patterns": [
            "reactive chemical + incompatible storage + heat/ignition",
            "toxic gas release + worker/community exposure",
            "runaway reaction + pressure rise + failed safeguards",
        ],
        "recommended_actions": [
            "Stop operations and isolate incompatible or unstable chemicals.",
            "Escalate toxic gas/runaway reaction risk to emergency command.",
            "Preserve process, gas, permit, and incident evidence.",
        ],
        "required_controls": ["compatibility checks", "RMP/PSM controls", "toxic gas detection", "emergency isolation", "community notification"],
        "example_questions": [
            "What makes ammonium nitrate storage dangerous?",
            "How should toxic gas release risk be handled?",
            "What controls reduce runaway reaction risk?",
        ],
        "source_groups": ["EPA RMP", "OSHA PSM", "OSHA Combustible Dust", "CSB Investigations"],
        "default_compound_rules": ["toxic/reactive chemical + abnormal process + exposure = critical"],
    },
}


DEFAULT_DOMAIN = "manufacturing"


def list_domains() -> list[dict[str, Any]]:
    return list(DOMAINS.values())


def get_domain(domain_id: str | None = None) -> dict[str, Any]:
    key = domain_id or DEFAULT_DOMAIN
    return DOMAINS.get(key, DOMAINS[DEFAULT_DOMAIN])


def domain_ids() -> list[str]:
    return list(DOMAINS.keys())

