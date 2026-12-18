import time

# In-memory cache:
# Key   = user-specific cache key
# Value = (cached data, expiry timestamp)

ticket_cache = {}

# Cache lifetime: 5 minutes
CACHE_TTL = 300

def get_cache(key: str):
    """
    Retrieve cached data if it exists and has not expired.
    """

    cached_item = ticket_cache.get(key)

    if cached_item is None:
        return None

    cached_data, expiry_time = cached_item

    # Remove expired cache entries.
    if time.time() > expiry_time:
        ticket_cache.pop(key, None)
        return None

    return cached_data


def set_cache(key: str, data):
    """
    Store data in the cache for the configured duration.
    """

    expiry_time = time.time() + CACHE_TTL

    ticket_cache[key] = (data, expiry_time)


def invalidate_cache(key: str):
    """
    Remove a particular cache entry.
    """

    ticket_cache.pop(key, None)


def clear_all_cache():
    """
    Clear all cached entries.
    """

    ticket_cache.clear()
