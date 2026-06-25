# multi-agent-langgraph-mcp
A production-ready, multi-agent using LangGraph and the Model Context Protocol (MCP).

## Repository Structure
├── .env.example  
├── README.md              # Architectural blueprint & Mermaid diagrams  
├── pyproject.toml         # Python dependency configurations (uv/poetry)  
├── src/  
│   ├── graph.py           # Core LangGraph orchestration and compilation  
│   ├── state.py           # Shared Pydantic/TypedDict state schemas  
│   ├── agents/            # Individual agent node definitions  
│   │   ├── database_agent.py  
│   │   ├── auditor_agent.py  
│   │   └── reporter_agent.py  
│   └── mcp/  
│       └── server.py      # FastMCP tool server querying mock SQLite  
└── tests/  
    └── test_hallucination.py # Automated unit tests for data verification  

