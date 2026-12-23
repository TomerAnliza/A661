import threading

# 1 lock order.


# 2 Re-entrant locl
l = threading.RLock()
print("before first acquire")
l.acquire()
print("before second acquire")
l.acquire()
print("acquired lock twice")


# t1 = threading.Thread()

# 3: stop waiting
# t1.join(timeout=30)
