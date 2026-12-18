import msgspec
from app.routes.BaseHandler import BaseHandler

class LogoutResponse(msgspec.Struct):
    success: bool
    message: str

class Logout(BaseHandler):
    async def get(self):
        self.clear_cookie("user")
        self.write(msgspec.json.encode(LogoutResponse(True, "Successfully logged out.")))