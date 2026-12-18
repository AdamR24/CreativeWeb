import os

from tortoise import Tortoise


async def init_db():
    if not os.path.exists("config"):
        os.mkdir("config")

    if os.getenv("DB_TYPE") == "sqlite":
        await Tortoise.init(db_url="sqlite://config/database.sqlite", modules={"models": ["app.utils.database"]}, _enable_global_fallback=True)
    elif os.getenv("DB_TYPE") == "mariadb":
        raise NotImplementedError("MariaDB support is not implemented yet, please use sqlite")
    else:
        print("Invalid DB_TYPE specified, expected <sqlite, mariadb>")


    if not os.path.exists("config/firstrun.txt"):
        await Tortoise.generate_schemas()
        with open("config/firstrun.txt", "w") as f:
            f.write("1")