"""In-process cursor service and two clients. No network access."""


class Unavailable(Exception):
    pass


def service(c):
    failed = False

    def request(token):
        nonlocal failed
        if token == "c7" and not failed:
            failed = True
            raise Unavailable("503")
        nxt, lo, hi = c.execute(
            "SELECT next_token,lo,hi FROM pages WHERE token=?", [token]
        ).fetchone()
        return list(range(lo, hi + 1)), nxt

    return request


def extract(request, strict):
    token = "start"
    visited = set()
    result = []
    while token is not None:
        if token in visited:
            raise ValueError("Cursor loop")
        visited.add(token)
        try:
            rows, nxt = request(token)
        except Unavailable:
            if not strict:
                break
            rows, nxt = request(token)  # one retry, then propagate
        result.extend(rows)
        token = nxt
    if strict and (len(set(result)) != 6 or len(result) != 6):
        raise ValueError("Partial register")
    return result
