import threading
import time

from logger import logger


def thread_function(name):
    logger.info(f"Thread {name}: starting")
    time.sleep(2)
    logger.info(f"Thread {name}: finishing")


if __name__ == "__main__":
    logger.info("Main    : before creating thread")
    x = threading.Thread(target=thread_function, args=(1,), daemon=True)
    logger.info("Main    : before running thread")
    x.start()
    logger.info("Main    : wait for the thread to finish")
    # x.join()
    logger.info("Main    : all done")
