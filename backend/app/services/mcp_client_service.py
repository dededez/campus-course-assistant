import json
from langchain_mcp_adapters.client import MultiServerMCPClient
from app.common.exceptions import BusinessException
from app.config import MCP_HOST, MCP_PATH, MCP_PORT


async def call_get_my_schedules(
    authorization: str, date: str | None = None
) -> dict:
    client = MultiServerMCPClient(
        {
            "campus": {
                "transport": "streamable_http",
                "url": f"http://{MCP_HOST}:{MCP_PORT}{MCP_PATH}",
                "headers": {"Authorization": authorization},
            }
        }
    )
    tools = await client.get_tools(server_name="campus")
    tool = next((t for t in tools if t.name == "get_my_schedules"), None)
    if tool is None:
        raise BusinessException(
            message="未找到工具【get_my_schedules】，请确认MCP服务是否正常启动"
        )
    payload = {}
    if date:
        payload["date"] = date
    result = await tool.ainvoke(payload)
    if isinstance(result, str):
        return json.loads(result)
    return json.loads(result[0]["text"])

