def historical_replay(route):
    if not isinstance(route, list):
        raise ValueError("route must be a list")
    return route.copy()