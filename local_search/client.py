import threading
import socket
import json
from time import time
from time import sleep
import errno

import sys

sys.path.append("/usr/local/lib")
# from rollereye import *


class Moorebot:
    def __init__(self, socket) -> None:
        self.socket = socket
        self.rid = self.read_msg(blocking=True)["rid"]
        self.current_rid = 0

    def wait_for_start(self):
        server_message = self.read_msg(blocking=True)
        if not server_message["type"] == "start":
            print("Expected start, but not received, exitting.")
            exit()
        print("Starting algorthim")

    def send_msg(self, msg):
        msg["rid"] = self.rid
        self.socket.send(json.dumps(msg).encode())

    def read_msg(self, blocking=True):
        while True:
            try:
                server_message = self.socket.recv(1024).decode()
                server_message = json.loads(server_message)
                return server_message
            except socket.error as e:
                err = e.args[0]
                if err == errno.EAGAIN or err == errno.EWOULDBLOCK:
                    if blocking:
                        sleep(0.1)
                        continue
                    else:
                        return None
                else:
                    raise e

    def move_to(self, dst):
        # TODO: Maybe read from message in between, to make sure you are not exitted
        while True:
            message = {"rid": 0, "type": "pose"}
            t = time()
            self.send_msg(message)
            response = self.read_msg(socket, blocking=True)
            print(
                f"Received response from server: {response}, with a delay of {time()-t}"
            )
            # rollereye.

    def response_query(self, query):
        pass

    def run(self):
        while True:
            server_message = self.read_msg()
            if not server_message is None:
                if server_message["type"] == "exit":
                    break
                if server_message["type"] == "query":
                    if server_message["counter"] >= 1:
                        print("No need to consider")
                        pass
                    else:
                        self.response_query(server_message)

            if not self.current_rid == self.rid:
                sleep(0.1)
                continue

            self.move_to((1, 1))


def client_program():
    SERVER_IP = socket.gethostname()
    SERVER_PORT = 5000

    client_socket = socket.socket()
    client_socket.connect((SERVER_IP, SERVER_PORT))
    client_socket.setblocking(False)

    moorebot = Moorebot(client_socket)

    moorebot.wait_for_start()

    moorebot.run()

    # rollereye.handle_exception(e.__class__.__name__ + ": " + e.message)
    # rollereye.stop()
    client_socket.close()  # close the connection


if __name__ == "__main__":
    client_program()
