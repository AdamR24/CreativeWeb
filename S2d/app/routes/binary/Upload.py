import os

import msgspec
from tortoise.exceptions import IntegrityError

from app.routes.BaseHandler import BaseHandler
from app.routes.binary.Responses import UploadResponse, build_binary_response
from app.utils.database.Binary import (
    Binary,
    BinaryAnalysis,
    BinaryDirectory,
    BinaryExport,
    BinaryFile,
    BinaryImport,
    BinarySection,
)
from app.utils.pe.PEParser import PEError, parse

MAX_UPLOAD = 64 * 1024 * 1024
UPLOAD_DIR = os.path.join("config", "uploads")


def find_upload(user, file_row):
    if user is not None:
        return Binary.get_or_none(owner=user, file=file_row)
    return Binary.get_or_none(owner=None, file=file_row)


class Upload(BaseHandler):
    async def post(self):
        parts = self.request.files.get("file")
        if not parts:
            self.set_status(400)
            return self.write(msgspec.json.encode(UploadResponse(False, "Missing file part.")))

        upload = parts[0]
        data = upload["body"]
        if len(data) > MAX_UPLOAD:
            self.set_status(413)
            return self.write(msgspec.json.encode(UploadResponse(False, "File exceeds the 64 MiB upload limit.")))

        private = self.get_body_argument("private", "false").strip().lower() in ("true", "1")
        user = await self.get_user()
        if private and user is None:
            self.set_status(400)
            return self.write(msgspec.json.encode(UploadResponse(False, "Private uploads require an account.")))

        try:
            result = parse(data)
        except PEError as e:
            self.set_status(400)
            return self.write(msgspec.json.encode(UploadResponse(False, str(e))))

        file_row = await BinaryFile.get_or_none(sha256=result["sha256"])
        if file_row is None:
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            blob_path = os.path.join(UPLOAD_DIR, result["sha256"])
            if not os.path.exists(blob_path):
                with open(blob_path, "wb") as f:
                    f.write(data)
            file_row = await BinaryFile.create(
                sha256=result["sha256"], md5=result["md5"], sha1=result["sha1"], size=len(data)
            )
            await BinaryAnalysis.create(
                file=file_row,
                machine=result["machine"],
                arch=result["arch"],
                magic=result["magic"],
                timestamp=result["timestamp"],
                characteristics=result["characteristics"],
                linker_major=result["linker_major"],
                linker_minor=result["linker_minor"],
                entry_point=result["entry_point"],
                image_base=result["image_base"],
                section_alignment=result["section_alignment"],
                file_alignment=result["file_alignment"],
                subsystem=result["subsystem"],
                dll_characteristics=result["dll_characteristics"],
                size_of_image=result["size_of_image"],
                section_count=result["section_count"],
            )
            for s in result["sections"]:
                await BinarySection.create(
                    file=file_row,
                    index=s["index"],
                    name=s["name"],
                    virtual_size=s["virtual_size"],
                    virtual_address=s["virtual_address"],
                    raw_size=s["raw_size"],
                    raw_offset=s["raw_offset"],
                    characteristics=s["characteristics"],
                    entropy=s["entropy"],
                )
            for d in result["directories"]:
                await BinaryDirectory.create(file=file_row, index=d["index"], name=d["name"], va=d["va"], size=d["size"])
            for i, imp in enumerate(result["imports"]):
                await BinaryImport.create(file=file_row, index=i, dll=imp["dll"], name=imp["name"], ordinal=imp["ordinal"], hint=imp["hint"])
            for i, exp in enumerate(result["exports"]):
                await BinaryExport.create(file=file_row, index=i, ordinal=exp["ordinal"], rva=exp["rva"], name=exp["name"], forwarder=exp["forwarder"])

        binary = await find_upload(user, file_row)
        duplicate = binary is not None
        if binary is None:
            name = (upload["filename"] or "unnamed.bin")[:255] or "unnamed.bin"
            try:
                binary = await Binary.create(name=name, private=private, owner=user, file=file_row)
            except IntegrityError:
                binary = await find_upload(user, file_row)
                duplicate = True

        self.set_status(200)
        return self.write(
            msgspec.json.encode(UploadResponse(True, "Upload complete.", duplicate, await build_binary_response(binary)))
        )
