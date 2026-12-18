import asyncio
import os

from tornado.httpserver import HTTPServer
from dotenv import load_dotenv
from app.utils.logging.Logger import Logger
from app.routes.Router import getRouter
from app.utils.database.Connection import init_db

logger = Logger()

async def main():
    load_dotenv()

    if not os.environ.get("COOKIE_SECRET"):
        logger.error("COOKIE_SECRET is not set, cannot sign session cookies.")
        raise SystemExit(1)

    await init_db()

    port = int(os.environ.get("PORT", 3000))
    if port < 0 or port > 65536:
        logger.error("Invalid port number, port should be between 1-65535")

    server = HTTPServer(getRouter())
    server.listen(port)

    logger.info(f"Listening on http://127.0.0.1:{port}")

    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())