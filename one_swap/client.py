import sys
import os
import math
import json
import socket
import errno
import time
import numpy as np
from pathlib import Path as P

sys.path.append("/usr/local/lib")
sys.path.append(str(P(__file__).absolute().parent.parent))
from rollereye import *

from shapely.geometry import Polygon

np.random.seed(0)

ACCEPTANCE_DISTANCE = 0.005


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

    def get_candidates_set(self, e):
        # Candidate set excludes a `margin` band around the domain boundary.
        min_x, min_y = self.domain.bounds[:2]
        max_x, max_y = self.domain.bounds[2:]
        min_x += self.margin
        max_x -= self.margin
        min_y += self.margin
        max_y -= self.margin
        count_x = (max_x - min_x) / e
        count_y = (max_y - min_y) / e
        candidates = np.mgrid[0:count_x, 0:count_y].T.reshape(-1, 2) * e
        candidates[:, 0] += min_x
        candidates[:, 1] += min_y
        return candidates

    def wait_for_start(self):
        def create_ball_density(cx, cy, sigma):
            def ball_density(y, x):
                dist = (y - cy) ** 2 + (x - cx) ** 2
                density = (dist - sigma**2) ** 2

                if isinstance(density, float):
                    if dist <= sigma**2:
                        return density
                    return 0
                density[dist > sigma**2] = 0
                return density

            return ball_density

        def density_func(y, x):
            return (pdf1(y, x) + pdf2(y, x) + pdf3(y, x) + pdf4(y, x)) / 4

        server_message = self.read_msg(blocking=True)
        if not server_message["type"] == "start":
            print("Expected start, but not received, exitting.")
            exit()

        a = server_message["a"]
        c = server_message["c"]
        sigma = server_message["sigma"]
        margin = server_message["margin"]
        shift_x = server_message["shift_x"]
        shift_y = server_message["shift_y"]
        e = server_message["e"]

        self.a = a
        self.c = c
        self.sigma = sigma
        self.margin = margin
        self.shift_x = shift_x
        self.shift_y = shift_y
        self.e = e

        pdf1 = create_ball_density(0 + shift_x, 0 + shift_y, sigma)
        pdf2 = create_ball_density(a + shift_x, a + shift_y, sigma)
        pdf3 = create_ball_density(a + 2 * c + shift_x, a + shift_y, sigma)
        pdf4 = create_ball_density(2 * (a + c) + shift_x, 0 + shift_y, sigma)
        my_print("Shift x", shift_x)
        my_print("Shift y", shift_y)
        my_print("a", a)
        my_print("c", c)
        my_print("sigma", sigma)

        min_x, max_x = (
            0 - sigma - margin + shift_x,
            2 * a + 2 * c + sigma + margin + shift_x,
        )
        min_y, max_y = 0 - sigma - margin + shift_y, a + 2 * sigma + margin + shift_y

        domain = Polygon(
            [[min_x, min_y], [min_x, max_y], [max_x, max_y], [max_x, min_y]]
        )
        self.domain = domain
        self.density_func = density_func
        self.candidates_set = self.get_candidates_set(e)
        print("Starting algorthim")

    def recv_all(self, total_bytes):
        data = b""
        while len(data) < total_bytes:
            remaining_bytes = total_bytes - len(data)
            packet = self.socket.recv(min(remaining_bytes, 1024))
            if not packet:
                break
            data += packet
        return data

    def send_msg(self, msg):
        msg["rid"] = self.rid
        data = json.dumps(msg).encode()
        data_length = len(data)
        self.socket.send(str(data_length).encode().rjust(10, b"0") + data)

    def read_msg(self, blocking=False):
        msg_length = int(self.recv_all(10))
        server_message = self.recv_all(msg_length).decode()
        server_message = json.loads(server_message)
        my_print("Received server message: ", server_message)
        if server_message.get("type") == "exit":
            raise Exception("Exit received")
        return server_message

    def move_to(self, dst):
        while True:
            message = {"type": "pose"}
            t = time.time()
            self.send_msg(message)
            response = self.read_msg(blocking=True)
            my_print(
                "Received response from server: {}, with a delay of {}. Dst is {}".format(
                    response, time.time() - t, dst
                )
            )
            xy = response["xy"]
            heading = response["heading"]

            distance = math.sqrt((dst[1] - xy[1]) ** 2 + (dst[0] - xy[0]) ** 2)
            my_print("distance is: ", distance)
            if distance < ACCEPTANCE_DISTANCE:
                rollereye.stop_move()
                break

            direction = (
                math.atan2(dst[1] - xy[1], dst[0] - xy[0]) / math.pi * 180
            )
            if direction < 0:
                direction += 360
            direction -= heading
            if direction < 0:
                direction += 360
            direction = 360 - direction

            Kp = 5
            control_speed = max(min(Kp * distance, 1), 0.15)
            my_print("control is: ", control_speed, direction)
            rollereye.set_translate_4(direction, control_speed)

    def response_query(self, query):
        pass

    def get_info(self):
        self.send_msg({"type": "info"})
        return self.read_msg(blocking=True)

    def get_cost_function(self, density_func, cx, cy):
        def func(y, x):
            return ((x - cx) ** 2 + (y - cy) ** 2) * density_func(y, x)

        return func

    def find_local_swap(self, center, neighbors, limited_candidates):
        msg = {
            "type": "find_local_swap",
            "center": center,
            "neighbors": neighbors,
            "limited_candidates": limited_candidates.tolist(),
        }
        self.send_msg(msg)
        response = self.read_msg(blocking=True)
        success = response["success"]
        new = response["candidate"]
        if success:
            if (
                math.sqrt((new[1] - center[1]) ** 2 + (new[0] - center[0]) ** 2)
                < ACCEPTANCE_DISTANCE
            ):
                my_print("VERY CLOSE", center, new)
                success = False

        return success, response["best_cost"], new

    def send_next_robot(self):
        msg = {"type": "next_robot"}
        self.send_msg(msg)

    def send_next_iteration(self):
        msg = {"type": "next_iteration"}
        self.send_msg(msg)

    def query_others(self):
        return False

    def run(self):
        rollereye.start()
        rollereye.timerStart()
        while True:
            if not self.current_rid == self.rid:
                server_message = self.read_msg()
                if server_message["type"] == "exit":
                    break
                elif server_message["type"] == "query":
                    if server_message["counter"] >= 1:
                        print("No need to consider")
                        pass
                    else:
                        self.response_query(server_message)
                elif server_message["type"] == "next_robot":
                    self.current_rid += 1
                elif server_message["type"] == "next_iteration":
                    self.current_rid = 0
                continue

            # My Turn!
            my_print("Getting info")
            info = self.get_info()
            location = info["xy"]
            neighbors = info["neighbors"]

            my_print("Send request to find a new swap")
            success, cost, new_center = self.find_local_swap(
                location,
                neighbors,
                self.candidates_set,
            )
            if success:
                my_print("Found a better center, moving to: ", new_center)
                self.move_to(new_center)
                self.send_next_iteration()
                self.current_rid = -1
            else:
                success = self.query_others()
                if success:
                    self.compound_move()
                    self.send_next_iteration()
                    self.current_rid = -1

            if success == False:
                my_print("No move found, sending signal for next robot")
                self.send_next_robot()
                server_message = self.read_msg(blocking=True)
                if server_message["type"] == "next_robot":
                    my_print("Server send signal to next robot")
                    self.current_rid += 1
                elif server_message["type"] == "next_iteration":
                    my_print("Server requested next iteration")
                    self.current_rid = 0

    def exit(self):
        rollereye.stop()
        self.socket.close()


def client_program():
    SERVER_IP = "192.168.1.58"
    SERVER_PORT = 5000

    client_socket = socket.socket()
    client_socket.connect((SERVER_IP, SERVER_PORT))

    moorebot = Moorebot(client_socket)

    moorebot.wait_for_start()

    try:
        moorebot.run()
    except Exception as e:
        my_print("An error here: ", e)
        pass
    moorebot.exit()


if __name__ == "__main__":
    client_program()
