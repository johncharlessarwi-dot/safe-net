"""Safe parsing helpers for persisted platform configuration values."""


def bounded_config_value(raw, default, converter, minimum, maximum):
    """Parse a persisted setting and fall back when it is invalid or out of range.

    Bounds are inclusive. Invalid numeric values (including NaN and infinity)
    never reach runtime configuration.
    """
    try:
        value = converter(raw) if raw not in (None, "") else default
        within_bounds = minimum <= value <= maximum
    except (TypeError, ValueError, OverflowError):
        return default

    return value if within_bounds else default
