from __future__ import annotations

import asyncio
import logging

from obsidian_mcp.config import AppSettings
from obsidian_mcp.mcp_server import run_stdio_server


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")


async def run() -> None:
    configure_logging()
    settings = AppSettings()
    logging.getLogger(__name__).info("app_start")
    await run_stdio_server(settings)


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
