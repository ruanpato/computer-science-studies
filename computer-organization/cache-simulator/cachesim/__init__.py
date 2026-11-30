"""A cache memory simulator: a main memory and a cache whose mapping, replacement and write
policies are chosen by parameter, with statistics, a view of the sets and replay of traces.

    from cachesim import Cache, CacheConfig

    cache = Cache(CacheConfig.build(cache_size=256, block_size=16, ways=2, replacement="fifo"))
    result = cache.access("R", 0x10010000, 4)
    result.hit, result.set_index, cache.stats.hit_rate
"""

from cachesim.cache import KINDS, AccessResult, Cache, Line, Stats
from cachesim.config import (
    MAPPINGS,
    REPLACEMENT_POLICIES,
    WRITE_POLICIES,
    CacheConfig,
    ConfigError,
    format_size,
    parse_size,
)
from cachesim.memory import AddressError, MainMemory
from cachesim.trace import TraceEntry, TraceError, parse_trace, read_trace, write_trace

__all__ = [
    "KINDS",
    "MAPPINGS",
    "REPLACEMENT_POLICIES",
    "WRITE_POLICIES",
    "AccessResult",
    "AddressError",
    "Cache",
    "CacheConfig",
    "ConfigError",
    "Line",
    "MainMemory",
    "Stats",
    "TraceEntry",
    "TraceError",
    "format_size",
    "parse_size",
    "parse_trace",
    "read_trace",
    "write_trace",
]
