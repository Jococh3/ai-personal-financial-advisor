import requests

MCP_URL = "http://10.4.36.195:8000/mcp"

def query_mcp(question):
    try:
        response = requests.post(
            MCP_URL,
            json={"question": question},
            timeout=30
        )

        return response.json()

    except Exception as e:
        return {"error": str(e)}

# def query_mcp(question):
#     return (
#         f"Demo Mode\n\n"
#         f"Question: {question}\n\n"
#         f"The MCP server is currently unavailable."
#     )    