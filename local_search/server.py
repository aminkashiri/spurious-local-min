import socket
import threading
import json
from time import sleep
from time import time

rid_to_arucoid = {0: 0, 1: 1, 2: 2}


class RobotHandler(threading.Thread):
    def __init__(self, socket) -> None:
        super(RobotHandler, self).__init__()
        self.socket = socket
        self.exit = False

    def stop(self):
        self.exit = True

    def run(self):
        while True:
            if self.exit:
                exit()
            sleep(1)
            continue
            message = self.socket.recv(1024).decode()
            if not message:
                sleep(0.1)
                continue
            message = json.loads(message)

            message_type = message["type"]
            print(f"A request from robot: {message['rid']}")

            response = {}
            if message_type == "pose":
                response["location"] = [0, 0]
                response["heading"] = 1.5
                response["time"] = time()

            socket.send(json.dumps(response).encode())


def server_program():
    robot_handlers = []


    host = socket.gethostname()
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
        robot_handler = RobotHandler(client_socket)
        robot_handlers.append(robot_handler)
        robot_handler.start()
        client_socket.send(json.dumps({"rid": len(robot_handlers)-1}).encode())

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
