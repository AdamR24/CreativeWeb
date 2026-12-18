import msgspec

from app.routes.BaseHandler import BaseHandler
from app.routes.binary.Responses import BinaryListItem, ListResponse
from app.utils.database.Binary import Binary


class List(BaseHandler):
    async def get(self):
        user = await self.get_user()
        own_rows = []
        if user is not None:
            own_rows = await Binary.filter(owner=user).order_by("-created_at").prefetch_related("file", "owner")
        public_rows = await Binary.filter(private=False).order_by("-created_at").prefetch_related("file", "owner")

        def item(row):
            return BinaryListItem(
                id=str(row.id),
                name=row.name,
                sha256=row.file.sha256,
                size=row.file.size,
                private=row.private,
                owner=row.owner.username if row.owner else None,
                created_at=row.created_at.isoformat(),
            )

        self.set_status(200)
        return self.write(
            msgspec.json.encode(
                ListResponse(True, "Success.", [item(r) for r in own_rows], [item(r) for r in public_rows])
            )
        )
