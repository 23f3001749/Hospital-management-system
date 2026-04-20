from functools import wraps
from flask import make_response, jsonify, request

_redis_client = None
_redis_available = False

def _get_redis():
    global _redis_client, _redis_available
    if _redis_client is not None:
        return _redis_client if _redis_available else None
    try:
        import redis
        _redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
        _redis_client.ping()
        _redis_available = True
        return _redis_client
    except Exception:
        _redis_available = False
        return None


def cache_response(timeout=300):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            client = _get_redis()
            if client:
                cache_key = f"cache:{request.path}:{request.query_string.decode()}"
                try:
                    cached = client.get(cache_key)
                    if cached:
                        import json
                        return make_response(jsonify(json.loads(cached)), 200)
                except Exception:
                    pass

            result = f(*args, **kwargs)

            if client:
                try:
                    if isinstance(result, tuple):
                        resp_data = result[0]
                    else:
                        resp_data = result
                    if hasattr(resp_data, 'response'):
                        body = b''.join(resp_data.response)
                        if isinstance(body, bytes):
                            body = body.decode('utf-8')
                        import json
                        json.loads(body)  # validate it's JSON
                        client.setex(cache_key, timeout, body)
                except Exception:
                    pass

            return result
        return wrapper
    return decorator


def invalidate_cache(pattern_prefix):
    client = _get_redis()
    if not client:
        return
    try:
        keys = client.keys(f"cache:{pattern_prefix}*")
        if keys:
            client.delete(*keys)
    except Exception:
        pass