import sys
import socket
import fcntl, os
import errno
from time import sleep

GATEWAY = '127.0.0.1'
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((GATEWAY,9999))
fcntl.fcntl(s, fcntl.F_SETFL, os.O_NONBLOCK)

if __name__ == "__main__":
    rid = 0
    current_moving = 0
    my_turn = rid == current_moving
    while True:
        try:
            msg = s.recv(4096)
        except socket.error as e:
            err = e.args[0]
            if err == errno.EAGAIN or err == errno.EWOULDBLOCK:
                sleep(1)
                print("No data available")
                msg = "NO_DATA"
            else:
                # a "real" error occurred
                print("ERROR: ", e)
                sys.exit(1)
        
        if msg == "NO_DATA":
            # move?
            pass
        elif msg == "NEXT_ROBOT":
            current_moving +=1
            continue

        if my_turn:
            info = get_info()
            loc = info.loc
            neighbors = info.n
