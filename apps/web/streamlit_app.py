from __future__ import annotations

import json
import os
from html import escape
from typing import Any

import requests
import streamlit as st


API_BASE_URL = os.getenv("ATLAS_API_BASE_URL", "http://localhost:8000")


def _severity_rank(severity: str) -> int:
    return {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(severity.lower(), 0)


def api_get(path: str) -> Any:
    response = requests.get(f"{API_BASE_URL}{path}", timeout=10)
    response.raise_for_status()
    return response.json()


def api_post(path: str, payload: dict[str, Any] | None = None) -> Any:
    response = requests.post(f"{API_BASE_URL}{path}", json=payload or {}, timeout=20)
    response.raise_for_status()
    return response.json()


def step_output(case: dict[str, Any], tool_name: str) -> dict[str, Any]:
    for step in case.get("step_results", []):
        if step.get("tool") == tool_name:
            return step.get("output") or {}
    return {}


def status_class(value: str) -> str:
    return {
        "triaged": "ok",
        "needs_review": "warn",
        "success": "ok",
        "requires_confirmation": "warn",
        "failed": "bad",
        "high": "bad",
        "medium": "warn",
        "low": "ok",
    }.get(value.lower(), "neutral")


def display_status(value: str | None) -> str:
    return {
        "needs_review": "Review",
        "triaged": "Triaged",
        "new": "New",
        "closed": "Closed",
        "requires_confirmation": "Confirm",
        "success": "Success",
        "failed": "Failed",
    }.get((value or "").lower(), value or "n/a")


def display_severity(value: str | None) -> str:
    return {
        "critical": "Critical",
        "high": "High",
        "medium": "Med",
        "low": "Low",
    }.get((value or "").lower(), value or "n/a")


def badge(text: str, value: str | None = None) -> None:
    label = value or text
    st.markdown(
        f'<span class="atlas-badge {status_class(label)}">{text}</span>',
        unsafe_allow_html=True,
    )


def kpi(column: Any, label: str, value: str | int) -> None:
    column.markdown(
        f"""
        <div class="atlas-kpi">
          <div class="atlas-kpi-label">{escape(label)}</div>
          <div class="atlas-kpi-value">{escape(str(value))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.set_page_config(page_title="Atlas MDR", layout="wide")
st.markdown(
    """
    <style>
    .block-container {padding-top: 1.3rem; padding-bottom: 2rem;}
    [data-testid="stSidebar"] {background: #101820;}
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e7edf3;
        border-radius: 8px;
        padding: 0.85rem 0.9rem;
    }
    .atlas-badge {
        display: inline-block;
        border-radius: 999px;
        padding: 0.16rem 0.55rem;
        margin: 0 0.25rem 0.25rem 0;
        font-size: 0.76rem;
        font-weight: 700;
        border: 1px solid transparent;
    }
    .atlas-badge.ok {background: #e8f6ef; color: #17613c; border-color: #b9e3cb;}
    .atlas-badge.warn {background: #fff4df; color: #7a4d00; border-color: #ffd58a;}
    .atlas-badge.bad {background: #fdebed; color: #8a1f2d; border-color: #f3b5bd;}
    .atlas-badge.neutral {background: #eef2f6; color: #344054; border-color: #d7dee7;}
    .atlas-panel {
        border: 1px solid #e4ebf2;
        border-radius: 8px;
        padding: 0.9rem 1rem;
        background: #ffffff;
        margin-bottom: 0.75rem;
    }
    .atlas-panel h4 {margin: 0 0 0.35rem 0;}
    .atlas-kpi {
        background: #ffffff;
        border: 1px solid #e7edf3;
        border-radius: 8px;
        padding: 0.85rem 0.9rem;
        min-height: 6.4rem;
    }
    .atlas-kpi-label {
        color: #344054;
        font-size: 0.82rem;
        margin-bottom: 0.65rem;
    }
    .atlas-kpi-value {
        color: #1d2433;
        font-size: 1.55rem;
        font-weight: 700;
        line-height: 1.1;
        white-space: normal;
        overflow-wrap: anywhere;
    }
    .atlas-muted {color: #667085; font-size: 0.88rem;}
    .atlas-step {
        border-left: 4px solid #d9e2ec;
        padding: 0.35rem 0 0.35rem 0.75rem;
        margin-bottom: 0.4rem;
    }
    .atlas-step.ok {border-left-color: #2e7d55;}
    .atlas-step.warn {border-left-color: #b97800;}
    .atlas-step.bad {border-left-color: #b42334;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Atlas MDR Automation Lab")

with st.sidebar:
    st.subheader("Atlas")
    st.code(API_BASE_URL)
    col_a, col_b = st.columns(2)
    if col_a.button("PowerShell"):
        st.session_state["last_demo"] = api_post("/demo/run/suspicious_powershell")
    if col_b.button("All Samples"):
        st.session_state["last_demo"] = api_post("/demo/load-sample-alerts")
    if "last_demo" in st.session_state:
        st.json(st.session_state["last_demo"])

try:
    health = api_get("/health")
    st.success(f"API status: {health['status']}")
except Exception as exc:
    st.error(f"API unavailable: {exc}")
    st.stop()

cases = api_get("/cases")
cases = sorted(cases, key=lambda item: _severity_rank(item["severity"]), reverse=True)
left, right = st.columns([0.28, 0.72], gap="large")

with left:
    st.subheader("Cases")
    if not cases:
        st.info("No cases yet.")
        selected_case_id = None
    else:
        labels = [f"{case['case_id']} | {case['severity'].upper()} | {case['title']}" for case in cases]
        choice = st.selectbox("Case", labels, label_visibility="collapsed")
        selected_case_id = cases[labels.index(choice)]["case_id"]
        selected_summary = cases[labels.index(choice)]
        st.markdown(
            f"""
            <div class="atlas-panel">
              <h4>{selected_summary['case_id']}</h4>
              <div class="atlas-muted">{selected_summary['title']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        badge(selected_summary["severity"].upper(), selected_summary["severity"])
        badge(selected_summary["status"].replace("_", " ").upper(), selected_summary["status"])

with right:
    if selected_case_id:
        case = api_get(f"/cases/{selected_case_id}")
        audit = api_get(f"/cases/{selected_case_id}/audit")
        mitre_output = step_output(case, "mitre.map")
        indicator_output = step_output(case, "indicator.extract")

        st.subheader(case["title"])
        summary_cols = st.columns(5)
        kpi(summary_cols[0], "Status", display_status(case["status"]))
        kpi(summary_cols[1], "Severity", display_severity(case["severity"]))
        kpi(summary_cols[2], "Confidence", (case.get("confidence") or "n/a").title())
        kpi(summary_cols[3], "MITRE", len(case.get("mitre_techniques", [])))
        kpi(summary_cols[4], "Audit Events", len(audit))

        tabs = st.tabs(["Triage", "Queries", "Workflow", "Audit", "Cloud Preview", "Raw Case"])
        with tabs[0]:
            st.markdown(
                f"""
                <div class="atlas-panel">
                  <h4>Analyst Summary</h4>
                  <div>{case.get('summary') or 'No summary yet.'}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if case.get("ai_summary"):
                ai = case["ai_summary"]
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Why it matters**")
                    st.write(ai.get("why_it_matters"))
                    st.markdown("**Recommended next steps**")
                    for item in ai.get("recommended_next_steps", []):
                        st.write(f"- {item}")
                with c2:
                    st.markdown("**Missing context**")
                    for item in ai.get("missing_context", []):
                        st.write(f"- {item}")
                    st.markdown("**Rules triggered**")
                    for item in ai.get("rules_triggered", []):
                        badge(item.replace("_", " "))

            st.markdown("**MITRE ATT&CK**")
            techniques = mitre_output.get("techniques") or []
            if techniques:
                for technique in techniques:
                    st.markdown(
                        f"""
                        <div class="atlas-panel">
                          <h4><a href="{technique['url']}" target="_blank">{technique['id']} · {technique['name']}</a></h4>
                          <div class="atlas-muted">{technique['reason']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No MITRE mapping generated.")

            with st.expander("Extracted indicators"):
                st.json(indicator_output.get("indicators") or {})

        with tabs[1]:
            queries = case.get("generated_queries", [])
            for query_format in ["generic", "kql", "logscale"]:
                grouped = [query for query in queries if query["format"] == query_format]
                if grouped:
                    st.markdown(f"**{query_format.upper()}**")
                    for query in grouped:
                        st.caption(query["description"])
                        st.code(query["query"])
        with tabs[2]:
            for step in case.get("step_results", []):
                css_class = status_class(step["status"])
                st.markdown(
                    f"""
                    <div class="atlas-step {css_class}">
                      <strong>{step['step_id']}</strong>
                      <span class="atlas-muted"> · {step['tool']} · {step['status']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.expander(f"{step['step_id']} · {step['tool']} · {step['status']}"):
                    st.json(step)
        with tabs[3]:
            st.dataframe(audit, use_container_width=True)
        with tabs[4]:
            preview = case.get("cloud_preview")
            if preview:
                st.warning("Preview only. Cloud calls remain disabled unless explicitly configured and confirmed.")
                c1, c2, c3 = st.columns(3)
                kpi(c1, "Route", "Preview")
                kpi(c2, "Allowed", "No" if not preview.get("allowed_to_send") else "Yes")
                kpi(c3, "Redacted Fields", len(preview.get("redacted_fields", [])))
                st.json(preview)
            else:
                st.info("No cloud preview generated.")
        with tabs[5]:
            st.json(case)

st.divider()
with st.expander("Manual Alert Ingestion"):
    payload_text = st.text_area(
        "POST /alerts/ingest payload",
        value=json.dumps(
            {
                "source": "mock_edr",
                "alert": {
                    "alert_id": "A-MANUAL-1",
                    "severity": "medium",
                    "process_name": "powershell.exe",
                    "command_line": "powershell.exe -enc SQBFAFgA...",
                    "timestamp": "2026-05-21T18:10:00Z",
                },
            },
            indent=2,
        ),
        height=220,
    )
    if st.button("Ingest Manual Alert"):
        try:
            st.json(api_post("/alerts/ingest", json.loads(payload_text)))
        except json.JSONDecodeError as exc:
            st.error(f"Invalid JSON: {exc}")
