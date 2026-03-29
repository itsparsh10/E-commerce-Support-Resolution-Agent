"""Structured resolution output."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class IssueType(str, Enum):
    refund = "refund"
    shipping = "shipping"
    payment = "payment"
    promo = "promo"
    fraud = "fraud"
    dispute = "dispute"
    other = "other"


class Decision(str, Enum):
    approve = "approve"
    deny = "deny"
    partial = "partial"
    needs_escalation = "needs_escalation"
    needs_more_info = "needs_more_info"


class ResolutionOutput(BaseModel):
    ticket_id: str
    classification: IssueType
    confidence: float = Field(ge=0.0, le=1.0)
    clarifying_questions: list[str] = Field(default_factory=list)
    decision: Decision
    rationale: str
    citations: list[str] = Field(
        default_factory=list,
        description="Only file_name::chunk_id strings (no excerpts).",
    )
    customer_response: str
    internal_notes: str
    compliance_passed: bool
    compliance_notes: str
    compliance_all_supported: bool = True
    compliance_hallucination: bool = False
