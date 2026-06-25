from typing import Literal
from langgraph.graph import StateGraph, START, END
from src.state import MultiAgentState, ComplianceReport, ComplianceInfraction


# ==========================================
# 1. Define the Node Functions
# ==========================================

def run_database_agent(state: MultiAgentState) -> dict:
    """Agent A: Queries the mock enterprise DB using an MCP tool."""
    print("--- [Agent A] Fetching Records from Database ---")
    user_query = state.get("query")

    # Mocking data payload returned via your MCP database tool
    mock_mcp_output = [
        {"transaction_id": "TX_9081", "amount": 15000, "flagged_account": True},
        {"transaction_id": "TX_9082", "amount": 4200, "flagged_account": False}
    ]

    # Return a dictionary updates the exact matching keys in MultiAgentState
    return {"raw_database_results": mock_mcp_output}


def run_compliance_agent(state: MultiAgentState) -> dict:
    """Agent B: Audits data against regulatory compliance rules."""
    print("--- [Agent B] Auditing Records for Compliance ---")
    db_records = state.get("raw_database_results") or []

    # In practice, pass 'db_records' into an LLM structured with a Pydantic schema.
    # Mocking structured output detection:
    mock_audit = ComplianceReport(
        is_compliant=False,
        infractions=[
            ComplianceInfraction(
                infraction_id="REG-ERR-04",
                severity="CRITICAL",
                reason="Transaction TX_9081 processed involving flagged high-risk counterparty."
            )
        ]
    )

    return {"compliance_report": mock_audit}


def run_reporter_agent(state: MultiAgentState) -> dict:
    """Agent C: Compiles an executive executive Markdown document."""
    print("--- [Agent C] Writing Executive Compliance Report ---")
    records = state.get("raw_database_results")
    audit = state.get("compliance_report")

    # Combine outputs into final asset layout
    md_report = f"""# Enterprise Compliance Audit Report

## 📊 Database Query Results
Processed {len(records or [])} financial transactions.

## ⚠️ Compliance Status
**Status:** {'PASSED' if audit and audit.is_compliant else 'FAILED'}

### Flagged Issues:
"""
    if audit:
        for issue in audit.infractions:
            md_report += f"- **[{issue.severity}]** {issue.reason} (Code: {issue.infraction_id})\n"

    return {"final_markdown_report": md_report}


# ==========================================
# 2. Compile & Stitch the StateGraph
# ==========================================

# Initialize the state-machine workflow
workflow = StateGraph(MultiAgentState)

# Add our independent processing modules (Nodes)
workflow.add_node("database_agent", run_database_agent)
workflow.add_node("compliance_agent", run_compliance_agent)
workflow.add_node("reporter_agent", run_reporter_agent)

# Map out the rigid execution path (Edges)
workflow.add_edge(START, "database_agent")
workflow.add_edge("database_agent", "compliance_agent")
workflow.add_edge("compliance_agent", "reporter_agent")
workflow.add_edge("reporter_agent", END)

# Compile into an executable application runtime
app = workflow.compile()

# ==========================================
# 3. Execution Driver (Local Testing)
# ==========================================
if __name__ == "__main__":
    initial_input = {
        "query": "Select all corporate card expenses exceeding $4,000 from the past 48 hours.",
        "hallucination_logs": []
    }

    print("🚀 Invoking Agentic Graph Pipeline...")
    final_state = app.invoke(initial_input)
    print("\n📬 Final Generated Executive Summary:\n")
    print(final_state.get("final_markdown_report"))

