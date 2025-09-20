from typing import Sequence

def _validate_series(series: Sequence[float], min_len: int) -> None:
    if not isinstance(series, (list, tuple)):
        raise TypeError("series must be a list or tuple of floats")
    if len(series) < min_len:
        raise ValueError(f"series needs at least {min_len} points")
