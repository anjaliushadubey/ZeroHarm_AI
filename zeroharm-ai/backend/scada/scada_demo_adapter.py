from __future__ import annotations

import os
from datetime import datetime
from typing import Any

from scada.scada_anomaly_agent import predict_scada_anomaly, scada_anomaly_status
from scada.scada_fault_classifier import predict_fault_type, scada_classifier_status
from scada.scada_risk_scoring import calculate_process_risk
from scada.tep_data_loader import load_tep_sample


ZONE_SAMPLE_INDEX = {
    "ZONE_B": 1800,
    "ZONE_C": 600,
    "ZONE_A": 25,
    "ZONE_D": 40,
    "ZONE_E": 55,
}


def _source_label(source: str, mode: str) -> str:
    if source == "TEP_SCADA_TRAINED_MODEL":
        return "TEP trained model"
    if source == "TEP_SCADA_DEMO_FALLBACK":
        return "Demo fallback"
    if mode == "auto":
        return "Auto mode"
    return "Demo fallback"


def get_demo_scada_signal_for_zone(zone_id: str) -> dict[str, Any]:
    if zone_id == "ZONE_B":
        risk = calculate_process_risk(0.63, True, "Fault_6", 0.84, "coke_oven")
        return {
            "zone_id": "ZONE_B",
            "timestamp": "2026-07-07T10:10:00",
            "source": "TEP_SCADA",
            "source_label": "Demo fallback",
            "trained_model_used": False,
            "process_risk_score": risk["process_risk_score"],
            "severity": risk["severity"],
            "is_anomaly": True,
            "predicted_fault": "Fault_6",
            "fault_confidence": 0.84,
            "explanation": "TEP process variables show abnormal behaviour mapped to Zone B process area.",
            "model_status": scada_anomaly_status(),
            "classifier_status": scada_classifier_status(),
        }
    if zone_id == "ZONE_C":
        risk = calculate_process_risk(0.34, True, None, None, "confined_space")
        return {
            "zone_id": zone_id,
            "timestamp": "2026-07-07T10:10:00",
            "source": "TEP_SCADA",
            "source_label": "Demo fallback",
            "trained_model_used": False,
            "process_risk_score": risk["process_risk_score"],
            "severity": risk["severity"],
            "is_anomaly": True,
            "predicted_fault": None,
            "fault_confidence": None,
            "explanation": "Moderate process deviation mapped to confined-space tank area.",
            "model_status": scada_anomaly_status(),
            "classifier_status": scada_classifier_status(),
        }
    risk = calculate_process_risk(0.12, False, None, None, "normal")
    return {
        "zone_id": zone_id,
        "timestamp": "2026-07-07T10:10:00",
        "source": "TEP_SCADA",
        "source_label": "Demo fallback",
        "trained_model_used": False,
        "process_risk_score": risk["process_risk_score"],
        "severity": risk["severity"],
        "is_anomaly": False,
        "predicted_fault": None,
        "fault_confidence": None,
        "explanation": "TEP process variables are mapped as normal for this zone.",
        "model_status": scada_anomaly_status(),
        "classifier_status": scada_classifier_status(),
    }


def get_trained_scada_signal_for_zone(zone_id: str, anomaly_only: bool = False) -> dict[str, Any]:
    status = scada_anomaly_status()
    if not status.get("trained"):
        raise FileNotFoundError("SCADA anomaly model is not trained.")

    split = "faulty_test" if zone_id in {"ZONE_B", "ZONE_C"} else "faultfree_test"
    sample_index = ZONE_SAMPLE_INDEX.get(zone_id, 0)
    loaded = load_tep_sample(split, sample_index)
    df = loaded["df"]
    if df.empty:
        raise ValueError(f"No TEP rows available for {split}.")

    sample_index = int(loaded["sample_index"])
    row = df
    anomaly = predict_scada_anomaly(row)[0]

    fault_prediction: dict[str, Any] = {
        "predicted_fault": None,
        "fault_confidence": None,
        "top_faults": [],
    }
    classifier_status = scada_classifier_status()
    if not anomaly_only and classifier_status.get("trained"):
        try:
            fault_prediction = predict_fault_type(row)
        except (FileNotFoundError, ValueError):
            pass

    predicted_fault = fault_prediction.get("predicted_fault")
    fault_confidence = fault_prediction.get("fault_confidence")
    risk = calculate_process_risk(
        float(anomaly["anomaly_score"]),
        bool(anomaly["is_anomaly"]),
        str(predicted_fault) if predicted_fault else None,
        float(fault_confidence) if fault_confidence is not None else None,
        "coke_oven" if zone_id == "ZONE_B" else "process",
    )

    return {
        "zone_id": zone_id,
        "timestamp": datetime.utcnow().replace(microsecond=0).isoformat() + "Z",
        "source": "TEP_SCADA_TRAINED_MODEL",
        "source_label": "TEP trained model",
        "trained_model_used": True,
        "anomaly_only": anomaly_only,
        "process_risk_score": risk["process_risk_score"],
        "severity": risk["severity"],
        "is_anomaly": bool(anomaly["is_anomaly"]),
        "predicted_fault": predicted_fault,
        "fault_confidence": fault_confidence,
        "top_faults": fault_prediction.get("top_faults", []),
        "anomaly_score": anomaly["anomaly_score"],
        "sample_source": split,
        "sample_index": sample_index,
        "explanation": risk["explanation"],
        "model_status": status,
        "classifier_status": classifier_status,
    }


def get_latest_scada_signal_for_zone(zone_id: str, mode: str | None = None, anomaly_only: bool = False) -> dict[str, Any]:
    selected_mode = (mode or os.getenv("SAFETWIN_SCADA_MODE") or "auto").lower()
    if selected_mode == "demo":
        signal = get_demo_scada_signal_for_zone(zone_id)
        signal["mode"] = "demo"
        return signal
    if selected_mode == "trained":
        signal = get_trained_scada_signal_for_zone(zone_id, anomaly_only=anomaly_only)
        signal["mode"] = "trained"
        return signal
    if selected_mode != "auto":
        raise ValueError("SCADA mode must be one of: auto, trained, demo.")
    try:
        signal = get_trained_scada_signal_for_zone(zone_id, anomaly_only=anomaly_only)
        signal["mode"] = "auto"
        signal["source_label"] = _source_label(signal["source"], "auto")
        return signal
    except (FileNotFoundError, ValueError):
        signal = get_demo_scada_signal_for_zone(zone_id)
        signal["source"] = "TEP_SCADA_DEMO_FALLBACK"
        signal["source_label"] = "Demo fallback"
        signal["mode"] = "auto"
        signal["mode_note"] = "Auto mode fell back to deterministic demo signal because trained SCADA data/model is not ready."
        return signal
