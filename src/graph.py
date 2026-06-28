import os
import json
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, START, END

from src.state import MultiAgentState, ComplianceReport
# Import the tool function directly from your MCP server module
from src.mcp.server import query_financial_database

# Load environment variables (Make sure ANTHROPIC_API_KEY is set in your .env file)
load_dotenv()

# ==========================================
# 1. Initialize LLM and Bind MCP Tools
# ==========================================
# Initialize the model
model = ChatAnthropic(model="claude-3-5-sonnet-20240620", temperature=0)

# Bind your FastMCP Python function as a tool directly to the model framework
tools = [query_financial_database]
model_with_tools = model.bind_tools(tools)


# ==========================================
# 2. Updated Node Functions with Live Tools
# ==========================================

def run_database_agent(state: MultiAgentState) -> dict:
    """Agent A: Generates the correct SQL and calls the local database tool."""
    print("--- [Agent A] Fetching Records via MCP Tool ---")
    user_query = state.get("query")

    system_prompt = (
        "You are a database engineering agent. Translate the user's natural language request "
        "into a valid SQL query and execute it using the query_financial_database tool. "
        "Return the raw string results exactly as provided by the tool."
    )

    # Prompt the LLM with tool access
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_query}
    ]

    response = model_with_tools.invoke(messages)

    # Execute tool call dynamically if the model requested it
    if response.tool_calls:
        tool_call = response.tool_calls[0]
        # Execute the function pythonically
        print(f"    [Executing Tool] Query: {tool_call['args']['sql_query']}")
        tool_output = query_financial_database(sql_query=tool_call['args']['sql_query'])
    else:
        # Fallback if the LLM didn't use the tool (e.g., if it wrote the SQL in text)
        tool_output = response.content

    # Clean the output into a dictionary if possible, or pass as raw text
    try:
        # Safely convert the string representation of a list of dicts back to Python data
        # Note: In production, use standard json formatting in your tool output
        cleaned_records = eval(tool_output) if isinstance(tool_output, str) and tool_output.startswith("[") else [
            {"raw_data": tool_output}]
    except Exception:
        cleaned_records = [{"raw_data": tool_output}]

    return {"raw_database_results": cleaned_records}


def run_compliance_agent(state: MultiAgentState) -> dict:
    """Agent B: Structured Output audit check."""
    print("--- [Agent B] Auditing Records for Compliance ---")
    db_records = state.get("raw_database_results") or []

    system_prompt = (
        "You are an expert financial compliance auditor. Analyze the following transaction logs. "
        "Identify any anomalies, such as transactions belonging to flagged accounts or suspicious transaction amounts. "
        "You must output your findings matching the ComplianceReport schema structure precisely."
    )

    # Force the model to output data that mirrors your Pydantic schema
    model_with_structured_output = model.with_structured_output(ComplianceReport)

    user_content = f"Database records to audit:\n{json.dumps(db_records)}"
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content}
    ]

    # This returns a fully populated ComplianceReport Pydantic instance natively
    structured_audit_report = model_with_structured_output.invoke(messages)

    return {"compliance_report": structured_audit_report}


def run_reporter_agent(state: MultiAgentState) -> dict:
    """Agent C: Summarization asset creation."""
    print("--- [Agent C] Writing Executive Compliance Report ---")
    records = state.get("raw_database_results")
    audit = state.get("compliance_report")

    system_prompt = (
        "You are a corporate communication officer. Write an executive summary report in Markdown. "
        "Summarize the findings clearly for a director-level review. Keep it concise, formal, and objective."
    )

    user_content = f"Raw Data:\n{json.dumps(records)}\n\nAudit Findings:\n{audit.model_dump_json() if audit else '{}'}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content}
    ]

    response = model.invoke(messages)

    return {"final_markdown_report": response.content}


# ==========================================
# 3. Compile & Stitch the StateGraph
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
# 4. Execution Driver (Local Testing)
# ==========================================
if __name__ == "__main__":
    # Test input string
    initial_input = {
        "query": "Give me all transactions from the system database.",
        "hallucination_logs": []
    }

    print("🚀 Invoking Live Agentic Graph Pipeline...")
    final_state = app.invoke(initial_input)
    print("\n📬 Final Generated Executive Summary:\n")
    print(final_state.get("final_markdown_report"))