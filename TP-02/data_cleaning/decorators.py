"""Exercise 3: decorators that add logging and timing to any function.

A decorator wraps a function to extend what it does without editing its
code (the Open/Closed Principle: open for extension, closed for
modification).
"""

import functools
import time


def log_action(func):
    """Print a message when ``func`` starts, finishes or fails."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        name = func.__qualname__
        print(f"[LOG] Starting {name}")
        try:
            result = func(*args, **kwargs)
        except Exception:
            print(f"[LOG] {name} failed")
            raise
        print(f"[LOG] Finished {name}")
        return result

    return wrapper


def log_time(func):
    """Measure how long ``func`` takes and print it in seconds."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            print(f"[TIME] {func.__qualname__} took {elapsed:.4f} s")

    return wrapper
