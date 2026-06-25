from typing import TypedDict, List, Optional
from pydantic import BaseModel, Field


# Define structured output for the compliance auditor (Agent B)
class ComplianceInfraction(BaseModel):
    infraction_id: str = Field(description="Unique code identifying the violation.")
    severity: str = Field(description="Severity rating: LOW, MEDIUM, or CRITICAL.")
    reason: str = Field(description="Detailed explanation of why this flag was raised.")


class ComplianceReport(BaseModel):
    is_compliant: bool = Field(description="False if any infractions are found.")
    infractions: List[ComplianceInfraction] = Field(default_factory=list)


# Define the central graph state container
class MultiAgentState(TypedDict):
    # Inputs / Raw Data
    query: str
    raw_database_results: Optional[List[dict]]

    # Audit Results
    compliance_report: Optional[ComplianceReport]

    # Final Executive Artifacts
    final_markdown_report: Optional[str]

    # Telemetry & Security Guardrails
    hallucination_logs: List[str]
