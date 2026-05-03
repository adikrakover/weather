import asyncio
import shlex # ספרייה לפירוק פקודות בצורה חכמה
from contextlib import AsyncExitStack
from pathlib import Path
import sys
from typing import Optional

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class MCPClient:
    def __init__(self, command_str: str):
        # אנחנו שומרים את כל הפקודה (למשל "python weather_Israel.py")
        self.command_str = command_str
        self.client_name = Path(command_str.split()[-1]).stem.replace("-", "_")
        self.session: Optional[ClientSession] = None
        self._session_stack = AsyncExitStack()
        self._stdio_stack = AsyncExitStack()

    async def connect_to_server(self):
        """מפעיל את השרת בצורה תקינה גם ב-Windows"""
        
        # פירוק המחרוזת לרשימת ארגומנטים (מטפל נכון ברווחים וגרשיים)
        args = shlex.split(self.command_str)
        if not args:
            raise ValueError("Empty command provided")

        command = args[0] # בד"כ 'python' או 'uv'
        remaining_args = args[1:] # שאר הפרמטרים ושם הקובץ

        server_params = StdioServerParameters(
            command=command, 
            args=remaining_args, 
            env=None
        )

        stdio_transport = await self._stdio_stack.enter_async_context(
            stdio_client(server_params)
        )
        self.stdio, self.write = stdio_transport
        self.session = await self._session_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )

        await self.session.initialize()
        
        response = await self.session.list_tools()
        print(f"\n[Connected to {self.client_name}] Tools: {[tool.name for tool in response.tools]}")

    async def cleanup(self):
        try:
            await self._session_stack.aclose()
        except asyncio.CancelledError:
            pass
        finally:
            self.session = None
        await self._stdio_stack.aclose()