"""Minimal CDP client: connect to Chrome on port 9333, evaluate JS in a page."""
import json
import urllib.request
import websocket


def list_targets(port=9333):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list") as r:
        return json.load(r)


def find_page(port=9333, url_contains="ispik.srce.hr"):
    for t in list_targets(port):
        if t.get("type") == "page" and url_contains in t.get("url", ""):
            return t
    return None


class CDP:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=30)
        self._id = 0

    def call(self, method, params=None):
        self._id += 1
        msg = {"id": self._id, "method": method, "params": params or {}}
        self.ws.send(json.dumps(msg))
        while True:
            resp = json.loads(self.ws.recv())
            if resp.get("id") == self._id:
                if "error" in resp:
                    raise RuntimeError(resp["error"])
                return resp.get("result", {})

    def eval(self, expression, await_promise=False):
        r = self.call("Runtime.evaluate", {
            "expression": expression,
            "returnByValue": True,
            "awaitPromise": await_promise,
        })
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"])
        return r["result"].get("value")

    def close(self):
        self.ws.close()


def get_token(port=9333):
    page = find_page(port)
    if not page:
        raise RuntimeError("No ispik page found in Chrome on port %d" % port)
    cdp = CDP(page["webSocketDebuggerUrl"])
    try:
        token = cdp.eval("localStorage.getItem('jwt_token')")
    finally:
        cdp.close()
    if not token:
        raise RuntimeError("No jwt_token in localStorage; log in first")
    return token


if __name__ == "__main__":
    print(get_token())
