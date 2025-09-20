_registry = {}

def register(name: str):
    def decorator(func):
        def _runner(*args, **kwargs):
            # just forward all args/kwargs to original function
            return func(*args, **kwargs)
        _runner.__name__ = func.__name__
        _runner.__doc__ = func.__doc__
        _registry[name.upper()] = _runner
        return _runner
    return decorator

def get_indicator(name: str):
    return _registry.get(name.upper())

def list_indicators():
    return sorted(_registry.keys())
