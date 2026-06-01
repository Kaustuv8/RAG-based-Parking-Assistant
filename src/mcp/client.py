from mcp import ClientSession
from mcp.client.stdio import (
    stdio_client,
    StdioServerParameters
)

session = None
streams_context = None


async def initialize_mcp():

    global session
    global streams_context

    server_params = StdioServerParameters(
        command="python",

        args=["-m", "src.mcp.dbTool"]    
    )

    streams_context = stdio_client(server_params)

    read_stream, write_stream = await streams_context.__aenter__()

    session = ClientSession(read_stream, write_stream)

    await session.initialize()

    print("MCP initialized!")

    return session