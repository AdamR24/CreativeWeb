import os

from tornado.routing import RuleRouter, Rule, PathMatches
from tornado.web import Application

from app.routes.auth.Login import Login
from app.routes.auth.Logout import Logout
from app.routes.auth.Me import Me
from app.routes.auth.Register import Register
from app.routes.binary.Get import Get
from app.routes.binary.List import List
from app.routes.binary.Upload import Upload
from app.routes.ws.WS import Websocket


def getSettings():
    secret = os.environ.get("COOKIE_SECRET")
    if not secret:
        raise RuntimeError("COOKIE_SECRET must be set before the server can sign cookies.")
    return {"cookie_secret": secret}


def getAuthApp():
    return Application([
        (r"/api/v1/auth/login", Login),
        (r"/api/v1/auth/register", Register),
        (r"/api/v1/auth/me", Me),
        (r"/api/v1/auth/logout", Logout),
    ], **getSettings())


def getBinaryApp():
    return Application([
        (r"/api/v1/binary/upload", Upload),
        (r"/api/v1/binary/list", List),
        (r"/api/v1/binary/([0-9a-fA-F-]+)", Get),
    ], **getSettings())

def getWSApp():
    return Application([
        (r"/api/v1/ws", Websocket),
    ], **getSettings())


def getRouter():
    return RuleRouter([
        Rule(PathMatches("/api/v1/auth/.*"), getAuthApp()),
        Rule(PathMatches("/api/v1/binary/.*"), getBinaryApp()),
        Rule(PathMatches("/api/v1/ws.*"), getWSApp()),
    ])
