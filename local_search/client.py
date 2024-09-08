import threading
import socket
import json
from time import time
from time import sleep
import errno

import sys

sys.path.append("/usr/local/lib")
# from rollereye import *


def read_msg(socket, blocking=True):
    while True:
        try:
            server_message = socket.recv(1024).decode()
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


def move_to(client_socket, dst):
    # TODO: Maybe read from message in between, to make sure you are not exitted
    while True:
        message = {"rid": 0, "type": "pose"}
        t = time()
        client_socket.send(json.dumps(message).encode())
        response = read_msg(socket, blocking=True)
        print(f"Received response from server: {response}, with a delay of {time()-t}")
        # rollereye.


def client_program():
    SERVER_IP = socket.gethostname()
    SERVER_PORT = 5000
    current_rid = 0

    client_socket = socket.socket()
    client_socket.connect((SERVER_IP, SERVER_PORT))
    client_socket.setblocking(False)

    rid = read_msg(client_socket, blocking=True)["rid"]

    server_message = read_msg(client_socket, blocking=True)
    if not server_message["type"] == "start":
        print("Expected start, but not received, exitting.")
        exit()

    while True:
        if not current_rid == rid:
            sleep(0.1)
            continue

        move_to(socket, (1, 1))
        # server_message["type"] == "exit":
        #     moorebot_thread.exit = True
        #     moorebot_thread.join()
        #     break
        # sleep(0.1)
        # if not start_algorithm:
        #     sleep(0.1)
        #     continue
        # print("msg was: ", server_message)

    # rollereye.handle_exception(e.__class__.__name__ + ": " + e.message)
    # rollereye.stop()
    client_socket.close()  # close the connection


if __name__ == "__main__":
    client_program()
