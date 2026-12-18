import uuid as uuidlib
from typing import Optional

from tornado.web import RequestHandler

from app.utils.database.Auth import User


class BaseHandler(RequestHandler):
    async def get_user(self) -> Optional[User]:
        uid = self.get_secure_cookie("user")
        if not uid:
            return None
        try:
            user_id = uuidlib.UUID(uid.decode())
        except (ValueError, UnicodeDecodeError):
            return None
        return await User.get_or_none(id=user_id)
