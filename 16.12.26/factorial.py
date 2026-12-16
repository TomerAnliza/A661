import threading
import time


def factorial(n: int = 1000) -> None:
    if n < 0:
        raise ValueError("n must be non-negative")

    result = 1
    for i in range(2, n + 1):
        result *= i
    time.sleep(1)
    print(result)


if __name__ == "__main__":
    t = threading.Thread(target=factorial, args=(6,))
    t.start()
    t.join()
    print("main is done")
