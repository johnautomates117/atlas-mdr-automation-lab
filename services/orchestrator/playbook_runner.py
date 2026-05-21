from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from services.models.alerts import Alert
from services.models.cases import Case
from services.models.playbooks import Playbook, PlaybookRunResult, PlaybookStepResult
from services.storage.repositories import AtlasRepository
from services.telemetry.audit_log import write_audit_event
from services.tools.base import ToolContext
from services.tools.registry import ToolRegistry


class PlaybookRunner:
    def __init__(self, repository: AtlasRepository, registry: ToolRegistry) -> None:
        self.repository = repository
        self.registry = registry

    def run(self, playbook: Playbook, alert: Alert, case: Case) -> PlaybookRunResult:
        previous_outputs: dict[str, dict[str, Any]] = {}
        step_results: list[PlaybookStepResult] = []

        for step in playbook.steps:
            tool = self.registry.get(step.tool)
            input_payload = {
                "case_id": case.case_id,
                "alert_id": alert.alert_id,
                "alert": alert.model_dump(mode="json"),
                "previous_output_keys": sorted(previous_outputs.keys()),
            }
            if tool is None:
                error = f"Unknown tool: {step.tool}"
                result = PlaybookStepResult(
                    step_id=step.id,
                    tool=step.tool,
                    status="failed",
                    input_summary=self._input_summary(alert, previous_outputs),
                    output={},
                    error=error,
                )
                step_results.append(result)
                write_audit_event(
                    self.repository,
                    case_id=case.case_id,
                    action="tool_call",
                    tool=step.tool,
                    status="failed",
                    input_payload=input_payload,
                    output_payload={},
                    error=error,
                    details={"playbook_id": playbook.id, "step_id": step.id},
                )
                continue

            context = ToolContext(
                case_id=case.case_id,
                alert=alert,
                repository=self.repository,
                previous_outputs=previous_outputs,
            )
            try:
                output = tool.run(input_payload, context)
                status = "requires_confirmation" if step.requires_confirmation else "success"
                error = None
            except Exception as exc:  # pragma: no cover - defensive guard for demo safety
                output = {}
                status = "failed"
                error = str(exc)

            result = PlaybookStepResult(
                step_id=step.id,
                tool=step.tool,
                status=status,
                input_summary=self._input_summary(alert, previous_outputs),
                output=output,
                error=error,
            )
            step_results.append(result)
            previous_outputs[step.id] = output
            previous_outputs[step.tool] = output
            self._merge_tool_output(case, step.tool, output)
            write_audit_event(
                self.repository,
                case_id=case.case_id,
                action="tool_call",
                tool=step.tool,
                status=status,
                input_payload=input_payload,
                output_payload=output,
                privacy_route=getattr(tool, "privacy_route", "LOCAL_ONLY"),
                error=error,
                details={"playbook_id": playbook.id, "step_id": step.id},
            )

        case.step_results.extend(step_results)
        case.updated_at = datetime.now(timezone.utc)
        if any(step.status == "requires_confirmation" for step in step_results):
            case.status = "needs_review"
            run_status = "requires_confirmation"
        elif any(step.status == "failed" for step in step_results):
            case.status = "needs_review"
            run_status = "partial_failure"
        else:
            case.status = "triaged"
            run_status = "success"
        self.repository.upsert_case(case)
        return PlaybookRunResult(
            playbook_id=playbook.id,
            case_id=case.case_id,
            status=run_status,
            step_results=step_results,
        )

    @staticmethod
    def _input_summary(alert: Alert, previous_outputs: dict[str, dict[str, Any]]) -> str:
        return f"alert={alert.alert_id}; previous_outputs={len(previous_outputs)}"

    @staticmethod
    def _merge_tool_output(case: Case, tool_name: str, output: dict[str, Any]) -> None:
        if tool_name == "mitre.map":
            case.mitre_techniques = output.get("technique_ids", [])
        elif tool_name == "siem.generate_queries":
            case.generated_queries = output.get("queries", [])
        elif tool_name == "ai.local_triage_summary":
            case.ai_summary = output
            case.summary = output.get("triage_summary")
            case.confidence = output.get("confidence")
        elif tool_name == "ai.cloud_preview":
            case.cloud_preview = output

