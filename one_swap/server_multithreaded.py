import sys
import numpy as np
from pathlib import Path as P
import itertools

sys.path.append(str(P(__file__).absolute().parent.parent))
import socket
import threading
import json
from time import sleep
from time import time
import cv2
from matplotlib.path import Path
from localization.localize import localize_fast

from examples.example_extremely_bad import (
    domain,
    density_func,
    r,
    a,
    c,
    sigma,
    margin,
    shift_x,
    shift_y,
)
from scipy.spatial import Voronoi
from scipy.spatial._qhull import QhullError
from lloyds.voronoi_diagram import limit_voronoi_to_domain
from lloyds.integrate_over_polygon import integrate_over_polygon

RID_TO_ARUCOID = {0: 0, 1: 1, 2: 2}
E = 0.05

vid = cv2.VideoCapture(0)

vid.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 1200)

videro_writer = cv2.VideoWriter(
    "experiment.avi", cv2.VideoWriter_fourcc(*"MJPG"), 5, (1920, 1200)
)


def read():
    # Continuously grab frames so the OS-side capture queue never backs up;
    # without this, retrieve() returns stale frames when CPU is busy elsewhere.
    while True:
        ret = vid.grab()
        sleep(0.001)
        if not ret:
            break


reader_thread = threading.Thread(target=read, daemon=True)
reader_thread.start()

start_time = time()

from multiprocess import Pool

pool = Pool(16)


class RobotHandler(threading.Thread):
    def __init__(self, socket, rid) -> None:
        super(RobotHandler, self).__init__()
        self.socket = socket
        self.rid = rid
        self.aruco_id = RID_TO_ARUCOID[rid]
        self.exit = False
        self.send_msg({"rid": rid})
        self.next_robots_called = 0

    def get_cost_function(self, density_func, cx, cy):
        def func(y, x):
            return ((x - cx) ** 2 + (y - cy) ** 2) * density_func(y, x)

        return func

    def run(self):
        while True:
            if self.exit:
                exit()

            message = self.read_msg()
            if not message:
                print("EXITING ROBOT HANDLER.")
                exit()
            message = json.loads(message)

            message_type = message["type"]

            response = {}
            to_all = False
            if message_type == "pose":
                response["xy"], response["heading"] = self.get_location()
                while response["xy"] is None:
                    response["xy"], response["heading"] = self.get_location()
            elif message_type == "info":
                info = self.get_info()
                while info[0] is None:
                    info = self.get_info()
                response["xy"] = info[0]
                response["heading"] = info[1]
                response["neighbors"] = info[2]
                response["time"] = time()
            elif message_type == "find_local_swap":
                t = time()
                success, cost, new_center = self.find_local_swap(**message)
                print("Total time for computation: ", time() - t)
                response["success"] = success
                response["best_cost"] = cost
                if success:
                    response["candidate"] = new_center.tolist()
                else:
                    response["candidate"] = None
            elif message_type == "next_robot":
                self.next_robots_called += 1
                if self.next_robots_called == len(robot_handlers):
                    print("Sending next itration")
                    response["type"] = "next_iteration"
                else:
                    response["type"] = "next_robot"
                to_all = True
            elif message_type == "next_iteration":
                response["type"] = "next_iteration"
                to_all = True

            self.send_msg(response, to_all)

    def stop(self):
        self.exit = True

    def recv_all(self, total_bytes):
        data = b""
        while len(data) < total_bytes:
            remaining_bytes = total_bytes - len(data)
            packet = self.socket.recv(min(remaining_bytes, 1024))
            if not packet:
                break
            data += packet
        return data

    def read_msg(self):
        msg_length = int(self.recv_all(10))
        msg = self.recv_all(msg_length)
        return msg.decode()

    def send_msg(self, msg, to_all=False):
        if to_all:
            for robot_handler in robot_handlers:
                robot_handler.send_msg(msg)
            return

        data = json.dumps(msg).encode()
        data_length = len(data)
        self.socket.send(str(data_length).encode().rjust(10, b"0") + data)

    def get_neighbors(self, my_id, ids, locations):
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

    def scale_and_flip(self, locations, headings):
        new_headings = (360 - np.array(headings)).tolist()
        new_locations = []
        for location in locations:
            new_locations.append([location[0] / r, -1 * location[1] / r])
        return new_locations, new_headings

    def calculate_my_cost(self, centroids):
        try:
            vor = Voronoi(centroids)
        except QhullError:
            return float("inf")
        regions, vertices = limit_voronoi_to_domain(vor, domain)
        total_cost = 0
        for i, region in enumerate(regions):
            center = centroids[i]
            partition = vertices[region]
            total_cost += integrate_over_polygon(
                self.get_cost_function(density_func, center[0], center[1]),
                partition,
            )
        return total_cost

    def find_local_swap(self, center, neighbors, limited_candidates, **kwargs):
        def find_best_swap_util(candidate):
            candidate = np.array(candidate)
            if any((centroids == candidate).all(axis=1)):
                return 10000, None

            centroids_copy = centroids.copy()
            centroids_copy[0] = candidate
            cost = self.calculate_my_cost(centroids_copy)
            return cost, candidate

        def limit_candidates(all_candidates, center, neighbors):
            all_candidates = np.array(all_candidates)
            vor = Voronoi(np.vstack((center, neighbors)))
            regions, vertices = limit_voronoi_to_domain(vor, domain)

            region = regions[0]
            partition = vertices[region]

            p = Path(partition)
            mask = p.contains_points(all_candidates)
            return all_candidates[mask]

        limited_candidates = limit_candidates(limited_candidates, center, neighbors)

        centroids = np.vstack((center, neighbors))
        current_cost = self.calculate_my_cost(centroids)
        result = pool.map_async(
            find_best_swap_util,
            limited_candidates,
        )
        result = result.get()
        best_cost, best_candidate = min(result, key=lambda t: t[0])

        if best_cost < current_cost:
            return True, best_cost, best_candidate
        return False, current_cost, center

    def get_info(self):
        try:
            ret, frame = vid.retrieve()
            ids, locations, headings = localize_fast(frame)
            locations, headings = self.scale_and_flip(locations, headings)
            my_location = locations[ids.index(self.aruco_id)]
            neighbors = self.get_neighbors(self.aruco_id, ids, locations)
            return (
                [my_location[0], my_location[1]],
                headings[ids.index(self.aruco_id)],
                neighbors,
            )
        except Exception:
            return None, None, None

    def get_location(self):
        try:
            ret, frame = vid.retrieve()
            ids, locations, headings = localize_fast(frame)
            locations, headings = self.scale_and_flip(locations, headings)
            my_location = locations[ids.index(self.aruco_id)]
            return [my_location[0], my_location[1]], headings[ids.index(self.aruco_id)]
        except:
            return None, None

    def close(self):
        self.send_msg({"type": "exit"})
        self.socket.close()

    def send_start(self):
        msg = {"type": "start"}

        msg["a"] = a
        msg["c"] = c
        msg["sigma"] = sigma
        msg["margin"] = margin
        msg["shift_x"] = shift_x
        msg["shift_y"] = shift_y
        msg["e"] = E / r

        self.send_msg(msg)


robot_handlers = []


def server_program():

    host = "0.0.0.0"
    port = 5000

    server_socket = socket.socket()
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))

    server_socket.listen(3)
    while True:
        try:
            client_socket, address = server_socket.accept()
        except:
            print("Not accepting new clients anymore")
            break

        print(f"Connection from: {str(address)}, starting a new thread")
        robot_handler = RobotHandler(client_socket, len(robot_handlers))
        robot_handlers.append(robot_handler)
        robot_handler.start()
        if len(robot_handlers) == 3:
            break

    while True:
        try:
            command = input("Give command -> ")
        except:
            break
        if command == "start":
            for robot_handler in robot_handlers:
                robot_handler.send_start()
        if command == "exit":
            print(time() - start_time)
            break

    print("Closing sockets")
    server_socket.close()
    for robot_handler in robot_handlers:
        robot_handler.close()
        robot_handler.stop()
        robot_handler.join()


if __name__ == "__main__":
    server_program()
