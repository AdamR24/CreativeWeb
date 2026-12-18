from tornado.websocket import WebSocketHandler

class Websocket(WebSocketHandler):
    def open(self):
        self.write_message("WS connected.")

    def on_close(self):
        self.write_message("WS disconnected.")

    def on_message(self, message):
        if message == "ping":
            return self.write_message("pong")
        return None