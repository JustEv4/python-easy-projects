# defectors_style_bugs.py
# Simulating defect patterns in real projects like those in Defectors
# Bug type: async/await mismatch, shared mutable state, iterator exhaustion,
#          boundary condition omission, magic method inconsistency

import asyncio
from functools import lru_cache, total_ordering
from typing import List, Optional, Iterator


# BUG 1: Blocking call inside async function — freezes the entire event loop
async def fetch_config_async(config_source):
    """Simulates configuration retrieval in an async service, but contains blocking calls"""
    # Defectors projects like agno, vllm have had similar issues with synchronous blocking in async paths
    import time
    time.sleep(0.5)  # Blocking! Should use await asyncio.sleep
    return {"source": config_source, "loaded": True}


# BUG 2: Mutable default argument — state leaks across calls
class ConnectionPool:
    def __init__(self, connections: List[str] = []):  # BUG: mutable default
        self.connections = connections

    def add(self, conn: str):
        self.connections.append(conn)


# BUG 3: lru_cache on instance method — holds self forever, cannot be released
class DataProcessor:
    def __init__(self, name: str):
        self.name = name

    @lru_cache(maxsize=128)
    def process(self, value: int) -> int:
        # Each instance's process is cached, self is never released
        return value * len(self.name)


# BUG 4: total_ordering missing __eq__ — derived comparisons all wrong
@total_ordering
class Version:
    def __init__(self, major: int, minor: int):
        self.major = major
        self.minor = minor

    def __lt__(self, other):
        return (self.major, self.minor) < (other.major, other.minor)

    # Missing __eq__! Falls back to identity comparison
    # Result: Version(1, 0) == Version(1, 0) is False


# BUG 5: Iterator consumed twice — second time yields nothing
def read_lines() -> Iterator[str]:
    yield from ["line1", "line2", "line3"]


def process_data():
    lines = read_lines()
    first = list(lines)  # First consumption
    second = list(lines)  # BUG: already exhausted, returns []
    return first, second


# BUG 6: Boundary condition omission — empty input causes implicit failure
def find_first_admin(users: List[dict]) -> Optional[dict]:
    """Finds the first admin user. Returns None if not found."""
    for user in users:
        if user.get("role") == "admin":
            return user
    # No explicit handling of not-found case, caller assumes it must exist
    return None


def grant_permission(user_list: List[dict]):
    admin = find_first_admin(user_list)
    # If no admin exists, admin is None, the following line raises AttributeError
    return admin["username"].upper()


# BUG 7: bare except — swallows KeyboardInterrupt and all errors
def risky_operation():
    try:
        result = 1 / 0
    except:  # BUG: bare except, also catches KeyboardInterrupt/SystemExit
        pass
    return "done"


# BUG 8: Unclosed file handle — file descriptor leak
def read_config(path: str) -> str:
    f = open(path, "r")  # BUG: no with statement, no close
    return f.read()


# BUG 9: Loop closure capture — all lambdas share the final value
def create_handlers():
    handlers = []
    for i in range(3):
        handlers.append(lambda: i)  # All capture the same i
    return handlers  # Calling each returns 2, 2, 2


# BUG 10: async function decorated with property — returns coroutine instead of value
class LazyLoader:
    @property
    async def data(self):  # BUG: accessing .data returns coroutine, not data
        await asyncio.sleep(0.1)
        return {"status": "ok"}


# ========== Trigger scenarios ==========
async def demo_async_bugs():
    # BUG 1 triggered: blocks the event loop
    print("[BUG1] fetch_config_async blocking...")
    await fetch_config_async("db")

    # BUG 10 triggered: returns coroutine object
    loader = LazyLoader()
    result = loader.data  # Not awaited, gets coroutine
    print(f"[BUG10] loader.data is {type(result)}")  # <class 'coroutine'>


if __name__ == "__main__":
    # BUG 2: Cross-instance state leak
    p1 = ConnectionPool()
    p1.add("db1")
    p2 = ConnectionPool()  # Intended empty, actually shares with p1
    print(f"[BUG2] p2 connections: {p2.connections}")  # ['db1']

    # BUG 4: Equality comparison fails
    v1, v2 = Version(1, 0), Version(1, 0)
    print(f"[BUG4] v1 == v2: {v1 == v2}")  # False, should be True

    # BUG 5: Iterator exhaustion
    first, second = process_data()
    print(f"[BUG5] first={first}, second={second}")  # second is []

    # BUG 6: Empty list leads to None subscript
    try:
        grant_permission([])
    except TypeError as e:
        print(f"[BUG6] {e}")

    # BUG 9: Closure capture
    handlers = create_handlers()
    print(f"[BUG9] handler results: {[h() for h in handlers]}")  # [2, 2, 2]

    # BUG 7: bare except swallows errors
    print(f"[BUG7] risky_operation returned: {risky_operation()}")

    # Run async demo
    asyncio.run(demo_async_bugs())
