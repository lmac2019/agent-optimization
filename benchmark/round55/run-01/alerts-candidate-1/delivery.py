def route(routes, key):
    return routes.get(key.strip().upper(), routes.get('default', 'default'))
