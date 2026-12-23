"""
Shared logger for the examples in this folder.

Usage: from logger import logger
Docs: https://docs.python.org/3/library/logging.html#logrecord-attributes

Each line shows the time and the message, so you can see when each thread ran.
To see the debug messages too, call logger.setLevel("DEBUG") in the example.
"""

import logging
import sys

logging.basicConfig(
    format="%(levelname)s %(asctime)s: %(message)s",
    level=logging.DEBUG,
    datefmt="%H:%M:%S",
    stream=sys.stdout,  # the default, stderr, looks like an error in a notebook
)

logger = logging.getLogger("threading_examples")
