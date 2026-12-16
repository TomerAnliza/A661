from time import perf_counter
from urllib.request import urlopen

URL = "https://www.gutenberg.org/ebooks/3207.txt.utf-8"


def count_words(url: str) -> int:
    """Download text line by line and count whitespace-separated words."""
    total_words = 0

    with urlopen(url, timeout=30) as response:
        for line in response:
            text = line.decode("utf-8")
            total_words += len(text.split())

    return total_words


if __name__ == "__main__":
    start = perf_counter()
    total_words = count_words(URL)
    elapsed = perf_counter() - start

    print(f"Total words: {total_words:,}")
    print(f"Download and counting time: {elapsed:.6f} seconds")
