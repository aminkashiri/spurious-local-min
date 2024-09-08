# -*- coding: utf-8 -*-
import sys

sys.path.append("/usr/local/lib")
from rollereye import *
from time import time

rollereye.start()


def start():
    rollereye.timerStart()
    # rollereye.set_rotationSpeed(100)
    # rollereye.set_translationSpeed(0.3)
    tbi = rollereye.getTimerTime()
    # t = time()
    # print("Time: ", rollereye.getTimerTime())
    # i = 0
    while rollereye.getTimerTime() - tbi <= 2000:
        # rollereye.set_translate_rotate(2,270)
        # t = time()
        # rollereye.set_translationSpeed(1, 30)
        rollereye.set_translate_4(30, 1)
        # print("While time: ", time()-t)
        # print("Time: ", rollereye.getTimerTime()-tbi)


if __name__ == "__main__":
    try:
        start()
    except Exception as e:
        print(e)
        rollereye.handle_exception(e.__class__.__name__ + ": " + e.message)
    rollereye.stop()
