import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import sys

async def run():
    server_params = StdioServerParameters(
        command="docker",
        args=["exec", "-i", "gsheet-mcp-fast", "python", "server.py"],
    )
    print("Connecting to stdio MCP server...")
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("Initialized successfully!")
                
                tools = await session.list_tools()
                print("\nTools available:")
                for tool in tools.tools:
                    print(f"- {tool.name}: {tool.description}")
                    
                print("\nTesting read action on Sheet1!A1...")
                result = await session.call_tool(
                    "manage_spreadsheet", 
                    arguments={
                        "spreadsheet_id": "1wAKsp2wu4NQJFUu9dt9rBHL0SsfzTF-PBaHOOjZzw_0",
                        "range_name": "Sheet1!A1",
                        "action": "read"
                    }
                )
                print("Read Result:", result)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(run())
