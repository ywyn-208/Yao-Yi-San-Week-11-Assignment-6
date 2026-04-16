"""
Monitoring utilities for the Assignment 6 secure agent workflow.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("agent_security.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("assignment6.monitoring")


class ExecutionMonitor:
    """
    Tracks execution outcomes and lightweight runtime metrics.
    """

    def __init__(self) -> None:
        self.metrics = {
            "total_executions": 0,
            "success_count": 0,
            "failure_count": 0,
            "blocked_count": 0,
            "review_count": 0,
            "average_execution_time": 0.0,
            "security_events": 0,
            "last_updated": None,
            "last_event": None,
        }

    def _touch(self) -> None:
        self.metrics["last_updated"] = datetime.now(timezone.utc).isoformat()

    def log_execution(
        self,
        execution_id: str,
        task: str,
        success: bool,
        execution_time: float,
        outcome: str = "success",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Update counters and emit a structured log entry.
        """
        self.metrics["total_executions"] += 1
        if success:
            self.metrics["success_count"] += 1
        else:
            self.metrics["failure_count"] += 1

        if outcome == "blocked":
            self.metrics["blocked_count"] += 1
        elif outcome == "review":
            self.metrics["review_count"] += 1

        total = self.metrics["total_executions"]
        current_avg = self.metrics["average_execution_time"]
        self.metrics["average_execution_time"] = (
            (current_avg * (total - 1)) + execution_time
        ) / total

        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "execution_id": execution_id,
            "task": task,
            "success": success,
            "outcome": outcome,
            "execution_time": round(execution_time, 4),
            "metadata": metadata or {},
        }
        self.metrics["last_event"] = event
        self._touch()

        if success:
            logger.info("execution=%s task=%s outcome=%s", execution_id, task, outcome)
        else:
            logger.error("execution=%s task=%s outcome=%s", execution_id, task, outcome)

    def log_security_event(
        self,
        event_type: str,
        user_id: str,
        detail: str,
        severity: str = "warning",
    ) -> None:
        """
        Emit a log entry for blocked or flagged content.
        """
        self.metrics["security_events"] += 1
        self._touch()

        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "detail": detail,
        }

        if severity == "error":
            logger.error(json.dumps(payload, ensure_ascii=False))
        else:
            logger.warning(json.dumps(payload, ensure_ascii=False))

    def get_metrics(self) -> Dict[str, Any]:
        return self.metrics.copy()

    def export_metrics(self, filename: str) -> None:
        payload = self.get_metrics().copy()
        payload["last_updated"] = datetime.now(timezone.utc).isoformat()
        with open(filename, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)


def health_check() -> Dict[str, str]:
    """
    Basic service health contract for the local script workflow.
    """
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
