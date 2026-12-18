import uuid as uuidlib

import msgspec

from app.routes.BaseHandler import BaseHandler
from app.routes.binary.Responses import GetResponse, build_binary_response
from app.utils.database.Binary import Binary


class Get(BaseHandler):
    async def get(self, binary_id):
        try:
            uid = uuidlib.UUID(binary_id)
        except ValueError:
            self.set_status(404)
            return self.write(msgspec.json.encode(GetResponse(False, "Not found.")))

        binary = await Binary.get_or_none(id=uid)
        if binary is None:
            self.set_status(404)
            return self.write(msgspec.json.encode(GetResponse(False, "Not found.")))

        user = await self.get_user()
        if binary.private and (user is None or user.id != binary.owner_id):
            self.set_status(404)
            return self.write(msgspec.json.encode(GetResponse(False, "Not found.")))

        return self.write(
            msgspec.json.encode(GetResponse(True, "Success.", await build_binary_response(binary)))
        )
