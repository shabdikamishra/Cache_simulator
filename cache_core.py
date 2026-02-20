# cache_core.py
import random

class CacheSimulator:
    def __init__(self, cache_size, block_size, associativity, policy):
        self.cache_size = cache_size
        self.block_size = block_size
        self.associativity = associativity
        self.policy = policy
        self.num_sets = (cache_size // block_size) // associativity

        self.cache = {i: [] for i in range(self.num_sets)}
        self.hits = 0
        self.misses = 0
        self.total_accesses = 0

    def access(self, address):
        block_number = address // self.block_size
        set_index = block_number % self.num_sets
        cache_set = self.cache[set_index]

        if block_number in cache_set:
            self.hits += 1
            if self.policy == "LRU":
                cache_set.remove(block_number)
                cache_set.append(block_number)
        else:
            self.misses += 1
            if len(cache_set) >= self.associativity:
                if self.policy == "FIFO":
                    cache_set.pop(0)
                elif self.policy == "LRU":
                    cache_set.pop(0)
                elif self.policy == "Random":
                    evict_index = random.randint(0, len(cache_set) - 1)
                    cache_set.pop(evict_index)
            cache_set.append(block_number)

        self.total_accesses += 1

    def simulate_trace(self, trace):
        for addr in trace:
            self.access(addr)

    def get_results(self):
        hit_rate = (self.hits / self.total_accesses) * 100 if self.total_accesses > 0 else 0
        miss_rate = 100 - hit_rate
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": hit_rate,
            "miss_rate": miss_rate,
            "total": self.total_accesses,
        }
