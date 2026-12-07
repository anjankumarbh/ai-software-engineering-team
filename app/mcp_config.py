import sys


PROJECT_MCP_CONFIG = {
    "mcpServers": {
        "project": {
            "command": sys.executable,
            "args": [
                "-m",
                "app.mcp_servers.project_server"
            ]
        }
    }
}