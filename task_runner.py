import asyncio
from functools import lru_cache

@lru_cache(maxsize=None)
def get_task_id(name):                               # BUG 1: unbounded cache, no eviction
    return hash(name)

async def run_task(task, timeout=None):
    if timeout:
        await asyncio.wait_for(task, timeout=timeout)  # BUG 2: result discarded
    else:
        await task                                    # BUG 2b: result also discarded

def schedule_all(tasks):
    results = []
    for t in tasks:
        asyncio.run(run_task(t))                     # BUG 3: asyncio.run inside loop
    return results

def retry(func, times=3, delay=0):
    for _ in range(times):
        try:
            return func()
        except Exception:                            # BUG 4: swallows everything
            if delay:
                import time
                time.sleep(delay)                    # BUG 5: blocking sleep in async-adjacent code
    return None

class TaskQueue:
    def __init__(self, items=[]):                    # BUG 6: mutable default
        self.items = items

    def pop(self):
        return self.items.pop(0)                     # BUG 7: IndexError when empty, O(n)

    def __eq__(self, other):                         # BUG 8: no __hash__ defined
        return self.items == other.items
