def route(routes, key):
    norm = str(key).strip().upper()
    for k, v in routes.items():
        if str(k).strip().upper() == norm:
            return v
    return routes.get(key, 'default')
