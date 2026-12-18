import msgspec
from typing import Optional
from app.routes.BaseHandler import BaseHandler

class MeResponse(msgspec.Struct):
    success: bool
    message: str
    username: Optional[str]

class Me(BaseHandler):
    async def get(self):
        user = await self.get_user()
        if not user:
            self.set_status(401)
            return self.write(msgspec.json.encode(MeResponse(False, "Not authenticated.", None)))

        return self.write(msgspec.json.encode(MeResponse(True, "Success.", user.username)))