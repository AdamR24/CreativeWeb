import uuid

from tortoise import Model
from tortoise.fields import CharField, Field, UUIDField


class User(Model):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    username = CharField(max_length=30, unique=True)
    hash = CharField(max_length=255)