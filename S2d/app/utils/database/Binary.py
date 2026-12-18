import uuid

from tortoise import Model
from tortoise.fields import (
    BigIntField,
    BooleanField,
    CharField,
    DatetimeField,
    FloatField,
    ForeignKeyField,
    IntField,
    UUIDField,
)


class BinaryFile(Model):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    sha256 = CharField(max_length=64, unique=True)
    md5 = CharField(max_length=32)
    sha1 = CharField(max_length=40)
    size = BigIntField()


class BinaryAnalysis(Model):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    file = ForeignKeyField("models.BinaryFile", related_name="analysis", on_delete="CASCADE")
    machine = IntField()
    arch = CharField(max_length=8)
    magic = CharField(max_length=5)
    timestamp = BigIntField()
    characteristics = IntField()
    linker_major = IntField()
    linker_minor = IntField()
    entry_point = BigIntField()
    image_base = BigIntField()
    section_alignment = IntField()
    file_alignment = IntField()
    subsystem = IntField()
    dll_characteristics = IntField()
    size_of_image = BigIntField()
    section_count = IntField()


class BinarySection(Model):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    file = ForeignKeyField("models.BinaryFile", related_name="sections", on_delete="CASCADE")
    index = IntField()
    name = CharField(max_length=8)
    virtual_size = BigIntField()
    virtual_address = BigIntField()
    raw_size = BigIntField()
    raw_offset = BigIntField()
    characteristics = IntField()
    entropy = FloatField()


class BinaryDirectory(Model):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    file = ForeignKeyField("models.BinaryFile", related_name="directories", on_delete="CASCADE")
    index = IntField()
    name = CharField(max_length=16)
    va = BigIntField()
    size = BigIntField()


class BinaryImport(Model):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    file = ForeignKeyField("models.BinaryFile", related_name="imports", on_delete="CASCADE")
    index = IntField()
    dll = CharField(max_length=255)
    name = CharField(max_length=255, null=True)
    ordinal = IntField(null=True)
    hint = IntField(null=True)


class BinaryExport(Model):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    file = ForeignKeyField("models.BinaryFile", related_name="exports", on_delete="CASCADE")
    index = IntField()
    ordinal = BigIntField()
    rva = BigIntField()
    name = CharField(max_length=255, null=True)
    forwarder = CharField(max_length=255, null=True)


class Binary(Model):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    name = CharField(max_length=255)
    private = BooleanField(default=False)
    owner = ForeignKeyField("models.User", related_name="binaries", null=True, on_delete="CASCADE")
    file = ForeignKeyField("models.BinaryFile", related_name="uploads", on_delete="CASCADE")
    created_at = DatetimeField(auto_now_add=True)

    class Meta:
        unique_together = (("owner", "file"),)
