import sqlite3
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP Server named "EnterpriseDataGateway"
mcp = FastMCP("EnterpriseDataGateway")


@mcp.tool()
def query_financial_database(sql_query: str) -> str:
    """
    Executes a read-only SQL query against the corporate transaction database.
    Use this tool to fetch transaction records, amounts, and account flags.
    """
    # Force read-only safety checks (Director-level guardrail)
    forbidden_keywords = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER"]
    if any(keyword in sql_query.upper() for keyword in forbidden_keywords):
        return "Error: Security violation. Only SELECT queries are permitted."

    try:
        conn = sqlite3.connect("mock_enterprise.db")
        # Configure row factory to return clean dictionaries
        conn.row_factory = lambda cursor, row: dict(
            zip([col[0] for col in cursor.description], row)
        )
        cursor = conn.cursor()

        cursor.execute(sql_query)
        results = cursor.fetchall()
        conn.close()

        return str(results)
    except Exception as e:
        return f"Database Error: {str(e)}"


if __name__ == "__main__":
    # Run the server using standard input/output (stdio) transport
    mcp.run(transport="stdio")

