import threading
import time


# Provided for you: the slow seat-map lookup.
# You don't need to change it.
def _check_seat_map():
    """Look up the seat map. This takes a moment."""
    time.sleep(0.005)

class TicketBooth:
    def __init__(self, available):
        self.available = available
        self._lock = threading.Lock()

    def reserve(self, count):
        """Book count seats, or return False
        if there aren't enough.
        """
        with self._lock:
            remaining = self.available
            if remaining < count:
                return False
            _check_seat_map()
            self.available = remaining - count
        return True