import sys
from pathlib import Path

sys.path.append(str(Path(__file__).absolute().parent.parent))
import socket
import threading
import json
from time import sleep
from time import time
import cv2
from localization.localize import localize_fast

rid_to_arucoid = {0: 0}

vid = cv2.VideoCapture(4)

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
        self.aruco_id = rid_to_arucoid[rid]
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

            self.socket.send(json.dumps(response).encode())

    def get_location(self):
        ret, frame = vid.retrieve()
        locations, headings = localize_fast(frame)
        return locations[self.aruco_id], headings[self.aruco_id]


def server_program():
    robot_handlers = []

    # host = socket.gethostname()
    host = "0.0.0.0"
    port = 5000

    server_socket = socket.socket()  # get instance
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # look closely. The bind() function takes tuple as argument
    server_socket.bind((host, port))  # bind host address and port together

    server_socket.listen(2)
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
        if command == "exit" or command == "start":
            for robot_handler in robot_handlers:
                robot_handler.socket.send(json.dumps({"type": command}).encode())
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
