import sys
import numpy as np
from pathlib import Path

sys.path.append(str(Path(__file__).absolute().parent.parent))
import socket
import threading
import json
from time import sleep
from time import time
import cv2
from localization.localize import localize_fast

from examples.example_extremely_bad import (
    domain,
    r,
    a,
    c,
    sigma,
    margin,
    shift_x,
    shift_y,
)
from scipy.spatial import Voronoi
from lloyds.voronoi_diagram import limit_voronoi_to_domain

RID_TO_ARUCOID = {0: 0}
E = 0.1

vid = cv2.VideoCapture(0)

width = vid.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
height = vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 1200)
fps = vid.get(cv2.CAP_PROP_FPS)


camera_lock = threading.Lock()


def read():
    while True:
        with camera_lock:
            ret = vid.grab()
        if not ret:
            break


reader_thread = threading.Thread(target=read, daemon=True)
reader_thread.start()


class RobotHandler(threading.Thread):
    def __init__(self, socket, rid) -> None:
        super(RobotHandler, self).__init__()
        self.socket = socket
        self.rid = rid
        self.aruco_id = RID_TO_ARUCOID[rid]
        self.exit = False

    def stop(self):
        self.exit = True

    def run(self):
        while True:
            if self.exit:
                exit()

            message = self.socket.recv(1024).decode()
            if not message:
                print("EXITING ROBOT HANDLER.")
                exit()
            message = json.loads(message)

            message_type = message["type"]
            # print(f"A request from robot: {message['rid']}")

            response = {}
            if message_type == "pose":
                response["xy"], response["heading"] = self.get_location()
                response["time"] = time()
            elif message_type == "info":
                info = self.get_info()
                response["xy"] = info[0]
                response["heading"] = info[1]
                response["neighbors"] = info[2]

            self.socket.send(json.dumps(response).encode())

    def get_neighbors(self, my_id, ids, locations):
        # TODO: locations is a dict, might be faster with other methods
        # TODO: Implement on this side, not robot's
        neighbors = []

        vor = Voronoi(locations)
        regions, vertices = limit_voronoi_to_domain(vor, domain)

        my_location = locations[ids.index(self.aruco_id)]
        my_d2 = np.max(np.sum((vertices[regions[0]] - my_location) ** 2, axis=1))
        for aruco_id, location, region in zip(ids, locations, regions):
            if aruco_id == my_id:
                continue

            d2 = max(np.max(np.sum((vertices[region] - location) ** 2, axis=1)), my_d2)
            if (
                (location[1] - my_location[1]) ** 2
                + (location[0] - my_location[0]) ** 2
            ) < 4 * np.sqrt(d2):
                neighbors.append(location)
        return neighbors

    def scale_and_flip(self, locations):
        new_locations = []
        for location in locations:
            new_locations.append([location[0] / r, -1 * location[1] / r])
        return new_locations

    def get_info(self):
        ret, frame = vid.retrieve()
        ids, locations, headings = localize_fast(frame)
        print("DEBUG HERE")
        locations = self.scale_and_flip(locations)
        print("Locations:")
        print(locations)
        print("bounds")
        print(domain.bounds)
        my_location = locations[ids.index(self.aruco_id)]
        neighbors = self.get_neighbors(self.aruco_id, ids, locations)
        return (
            [my_location[0], my_location[1]],
            headings[self.aruco_id],
            neighbors,
        )

    def get_location(self):
        ret, frame = vid.retrieve()
        ids, locations, headings = localize_fast(frame)
        locations = self.scale_and_flip(locations)
        my_location = locations[ids.index(self.aruco_id)]
        return [my_location[0], my_location[1]], headings[
            ids.index(self.aruco_id)
        ]

    def send_start(self):
        msg = {"type": "start"}

        msg["a"] = a
        msg["c"] = c
        msg["sigma"] = sigma
        msg["margin"] = margin
        msg["shift_x"] = shift_x
        msg["shift_y"] = shift_y
        msg["e"] = E / r

        self.socket.send(json.dumps(msg).encode())


def server_program():
    robot_handlers = []

    host = "0.0.0.0"
    port = 5000

    server_socket = socket.socket()
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))

    server_socket.listen(10)
    while True:
        # configure how many client the server can listen simultaneously
        try:
            client_socket, address = server_socket.accept()  # accept new connection
        except:
            print("Not accepting new clients anymore")
            break

        print(f"Connection from: {str(address)}, starting a new thread")
        # TODO: Check if I should somehow make this daemon
        robot_handler = RobotHandler(client_socket, len(robot_handlers))
        robot_handlers.append(robot_handler)
        robot_handler.start()
        client_socket.send(json.dumps({"rid": len(robot_handlers) - 1}).encode())

    while True:
        try:
            command = input("Give command -> ")
        except:
            break
        if command == "start":
            for robot_handler in robot_handlers:
                robot_handler.send_start()
        if command == "exit":
            break

    print("Closing sockets")
    server_socket.close()  # close the connection
    for robot_handler in robot_handlers:
        robot_handler.socket.close()
        robot_handler.stop()
        robot_handler.join()


if __name__ == "__main__":
    server_program()
