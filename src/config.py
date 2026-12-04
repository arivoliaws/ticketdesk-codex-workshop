"""Central configuration for TicketDesk."""
from __future__ import annotations

import os

DB_PATH = os.environ.get("TICKETDESK_DB", "ticketdesk.db")

PRIORITIES = ("low", "normal", "high", "urgent")
STATUSES = ("open", "pending", "closed")

# SLA targets: hours until the first response is due, keyed by priority tier.
SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72, "P4": 168}

# Support agents who may be assigned tickets.
AGENT_ROSTER = ("ana", "bo", "cy")

# Safety cap for the triage agent loop (model calls per run).
DEFAULT_MAX_STEPS = 8
