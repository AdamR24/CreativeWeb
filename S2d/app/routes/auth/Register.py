import msgspec
import string
from app.routes.BaseHandler import BaseHandler
from app.utils.auth.PasswordHash import PasswordHasher
from app.utils.database.Auth import User

class RegisterBody(msgspec.Struct):
    username: str
    password: str

class RegisterResponse(msgspec.Struct):
    success: bool
    message: str

hasher = PasswordHasher()
valid_chars = set(string.ascii_letters + string.digits + "_")

class Register(BaseHandler):
    async def post(self):
        try:
            body = msgspec.json.decode(self.request.body, type=RegisterBody)
        except msgspec.ValidationError as e:
            self.set_status(400) # Bad request
            return self.write(msgspec.json.encode(RegisterResponse(False, "Invalid body.")))

        username = body.username
        password = body.password

        user: User = await User.get_or_none(username=username)
        if user:
            self.set_status(409)
            return self.write(msgspec.json.encode(RegisterResponse(False, "Username is already taken.")))

        if not (5 <= len(username) <= 32):
            self.set_status(400)
            return self.write(msgspec.json.encode(RegisterResponse(False, "Username should be between 5 and 32 characters long.")))

        if not set(username).issubset(valid_chars):
            self.set_status(400)
            return self.write(msgspec.json.encode(RegisterResponse(False, "Username should only contain letters, numbers and underscores.")))

        if not (8 <= len(password) <= 64):
            self.set_status(400)
            return self.write(msgspec.json.encode(RegisterResponse(False, "Password should be between 8 and 64 characters long.")))

        user = User(username=username, hash=hasher.hash_password(password))
        await user.save()

        self.set_secure_cookie("user", str(user.id))
        self.set_status(200)
        return self.write(msgspec.json.encode(RegisterResponse(True, "Account Created. Please log in.")))