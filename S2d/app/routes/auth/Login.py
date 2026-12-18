import msgspec

from app.routes.BaseHandler import BaseHandler
from app.utils.auth.PasswordHash import PasswordHasher
from app.utils.database.Auth import User

class LoginBody(msgspec.Struct):
    username: str
    password: str

class LoginResponse(msgspec.Struct):
    success: bool
    message: str

hasher = PasswordHasher()

class Login(BaseHandler):
    async def post(self):
        try:
            body = msgspec.json.decode(self.request.body, type=LoginBody)
        except msgspec.ValidationError as e:
            self.set_status(400) # Bad request
            return self.write(msgspec.json.encode(LoginResponse(False, "Invalid body.")))

        username = body.username
        password = body.password

        user: User = await User.get_or_none(username=username)
        if not user or not hasher.verify_password(password, user.hash):
            self.set_status(401)
            return self.write(msgspec.json.encode(LoginResponse(False, "Invalid username or password.")))

        self.set_secure_cookie("user", str(user.id))
        self.set_status(200)
        return self.write(msgspec.json.encode(LoginResponse(True, "Logged in.")))