import socket
import threading
from time import sleep

rid_to_arucoid = {
    0:0,
    1:1,
    2:2
}

def handle_robot(conn, address):
    # receive data stream. it won't accept data packet greater than 1024 bytes
    while True:
        data = conn.recv(1024).decode()
        if not data:
            # if data is not received break
            sleep(0.1)
            continue
        print("from connected user: " + str(data))
        data = input(" -> ")
        conn.send(data.encode())  # send data to the client


def server_program():
    # get the hostname
    host = socket.gethostname()
    port = 5000  # initiate port no above 1024

    server_socket = socket.socket()  # get instance
    # look closely. The bind() function takes tuple as argument
    server_socket.bind((host, port))  # bind host address and port together

    server_socket.listen(2)
    while True:
        # configure how many client the server can listen simultaneously
        conn, address = server_socket.accept()  # accept new connection
        print(f"Connection from: {str(address)}, starting a new thread")
        thread = threading.Thread(
            target=handle_robot,
            args=(
                conn,
                address,
            ),
            daemon=True,
        )
        thread.start()

    # conn.close()  # close the connection


if __name__ == "__main__":
    server_program()
