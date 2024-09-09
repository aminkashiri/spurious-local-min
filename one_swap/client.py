import sys
import math
import json
import socket
import errno

sys.path.append("/usr/local/lib")
from rollereye import *


def my_print(*args):
    args = list(args)
    sys.stdout = sys.__stdout__
    while len(args) < 5:
        args.append(None)
    print(args[0], args[1], args[2], args[3], args[4])
    sys.stdout = open(os.devnull, "w")


class Moorebot:
    def __init__(self, socket):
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

    def read_msg(self, blocking=False):
        while True:
            try:
                server_message = self.socket.recv(1024).decode()
                server_message = json.loads(server_message)
                return server_message
            except socket.error as e:
                err = e.args[0]
                if err == errno.EAGAIN or err == errno.EWOULDBLOCK:
                    if blocking:
                        time.sleep(0.01)
                        continue
                    else:
                        return None
                else:
                    raise e

    def move_to(self, dst):
        # TODO: Maybe read from message in between, to make sure you are not exitted
        my_print("Moving to ", dst)
        while True:
            message = {"type": "pose"}
            t = time.time()
            self.send_msg(message)
            response = self.read_msg(blocking=True)
            my_print(
                "Received response from server: {}, with a delay of {}".format(
                    response, time.time() - t
                )
            )
            xy = response["xy"]
            heading = response["heading"]

            distance = math.sqrt((dst[1] - xy[1]) ** 2 + (dst[0] - xy[0]) ** 2)
            if distance < 0.02:
                break

            direction = (
                math.atan2(dst[1] - xy[1], dst[0] - xy[0]) / math.pi * 180
            )  # -180 < dir < 180
            if direction < 0:
                direction += 360
            direction -= heading
            if direction < 0:
                direction += 360

            Kp = 10
            control_speed = min(Kp * distance, 1)
            my_print("control is: ", control_speed, direction)
            rollereye.set_translate_4(direction, control_speed)

    def response_query(self, query):
        pass

    def run(self):
        rollereye.start()
        rollereye.timerStart()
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
                my_print("Not my turn")
                time.sleep(1)
                continue

            self.move_to((1, 1))
            self.exit()
            return

    def exit(self):
        # rollereye.handle_exception(e.__class__.__name__ + ": " + e.message)
        rollereye.stop()
        self.socket.close()  # close the connection


def client_program():
    SERVER_IP = "192.168.1.58"
    SERVER_PORT = 5000

    client_socket = socket.socket()
    client_socket.connect((SERVER_IP, SERVER_PORT))
    client_socket.setblocking(False)

    moorebot = Moorebot(client_socket)

    moorebot.wait_for_start()

    try:
        moorebot.run()
    except:
        pass
    moorebot.exit()


if __name__ == "__main__":
    client_program()

# # -*- coding: utf-8 -*-
# import sys

# sys.path.append("/usr/local/lib")
# from rollereye import *
# from time import time

# rollereye.start()


# def start():
#     rollereye.timerStart()
#     # rollereye.set_rotationSpeed(100)
#     # rollereye.set_translationSpeed(0.3)
#     tbi = rollereye.getTimerTime()
#     # t = time()
#     # print("Time: ", rollereye.getTimerTime())
#     # i = 0
#     while rollereye.getTimerTime() - tbi <= 2000:
#         # rollereye.set_translate_rotate(2,270)
#         # t = time()
#         # rollereye.set_translationSpeed(1, 30)
#         rollereye.set_translate_4(30, 1)
#         # print("While time: ", time()-t)
#         # print("Time: ", rollereye.getTimerTime()-tbi)


# if __name__ == "__main__":
#     try:
#         start()
#     except Exception as e:
#         print(e)
#         rollereye.handle_exception(e.__class__.__name__ + ": " + e.message)
#     rollereye.stop()
