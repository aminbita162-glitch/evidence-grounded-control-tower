"""Registration for F06 — Shipment Passport (P19-T01)."""

from __future__ import annotations

from tools.capgen.registration import synthetic_registration

CAPABILITY_ID = "F06"
invoke = synthetic_registration(CAPABILITY_ID)
