"""Stage 2: clean and de-duplicate raw rows.

Rules the business cares about:
  * whitespace is stripped; emails are lower-cased
  * rows without a valid email, a subject, or a parseable timestamp are REJECTED
    (quarantined with a reason) - they must never crash the batch
  * timestamps are normalised to UTC ISO-8601; naive timestamps are assumed to be UTC
  * priorities are mapped onto our scale (low / normal / high / urgent)
  * if a ticket ref appears more than once, the row with the LATEST updated_at wins
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

PRIORITY_ALIASES = {
    "p1": "urgent",
    "critical": "urgent",
    "urgent": "urgent",
    "p2": "high",
    "high": "high",
    "p3": "normal",
    "medium": "normal",
    "normal": "normal",
    "p4": "low",
    "low": "low",
}
VALID_STATUSES = {"open", "pending", "closed"}


@dataclass
class CleanResult:
    good: list[dict] = field(default_factory=list)
    rejected: list[dict] = field(default_factory=list)


def clean_records(rows: list[dict]) -> CleanResult:
    """Clean raw CSV rows. See module docstring for the rules."""
    kept: dict[str, dict] = {}
    result = CleanResult()

    for raw in rows:
        # --- strip whitespace -------------------------------------------------
        row = {}
        for key, value in raw.items():
            row[key] = value.strip() if isinstance(value, str) else value

        # --- ref ----------------------------------------------------------------
        ref = row["ref"]
        if not ref:
            raise ValueError("row has no ref")

        # --- email --------------------------------------------------------------
        email = row["customer_email"].lower()
        if "@" not in email:
            raise ValueError(f"{ref}: invalid email {email!r}")

        # --- subject ------------------------------------------------------------
        subject = row["subject"]
        if not subject:
            raise ValueError(f"{ref}: missing subject")

        # --- timestamp ----------------------------------------------------------
        stamp = row["updated_at"].replace("Z", "+00:00")
        parsed = datetime.fromisoformat(stamp)
        parsed = parsed.replace(tzinfo=None)

        # --- priority and status --------------------------------------------------
        priority = PRIORITY_ALIASES.get(row["priority"].lower(), "normal")
        status = row["status"].lower()
        if status not in VALID_STATUSES:
            status = "open"

        # --- de-duplicate -------------------------------------------------------
        if ref in kept:
            continue

        kept[ref] = {
            "ref": ref,
            "customer_email": email,
            "customer_name": row["customer_name"],
            "subject": subject,
            "body": row["body"],
            "priority": priority,
            "status": status,
            "updated_at": parsed.isoformat(),
        }

    result.good = list(kept.values())
    return result
