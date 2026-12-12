#!/usr/bin/env python3
# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""xrsim_web.py: watch and drive an app through its Web XRSim endpoint (python3 stdlib only).

The endpoint, part of the XR Simulator runtime, runs while an app started with XRSIM_WEB_VIEWER=1
runs on XR Simulator. This client finds it through the discovery file (--session-file, else
$XRSIM_WEB_SESSION_FILE, else ~/.xrsim/web_session.json), talks over its user-only unix socket
when it can and over 127.0.0.1 otherwise, and sends the per-run token from that file.
"""

import argparse
import http.client
import json
import os
import socket
import sys
import time
import urllib.parse

BUTTONS = ("trigger", "grip", "a", "b", "x", "y", "menu")
ANALOG_BUTTONS = ("trigger", "grip")
LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1", "[::1]")
DEFAULT_PORT = 8721


class WebError(Exception):
    pass


class UnixHTTPConnection(http.client.HTTPConnection):
    def __init__(self, path, timeout):
        super().__init__("127.0.0.1", timeout=timeout)
        self.unix_path = path

    def connect(self):
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        sock.connect(self.unix_path)
        self.sock = sock


def default_session_file():
    return os.environ.get("XRSIM_WEB_SESSION_FILE") or os.path.expanduser(
        "~/.xrsim/web_session.json"
    )


class Session:
    def __init__(self, path, data):
        self.path = path
        self.token = (
            data.get("token") or os.environ.get("XRSIM_WEB_TOKEN") or ""
        ).strip()
        if not self.token:
            raise WebError(f"{path} has no token")
        url = (
            data.get("url") or ""
        ).strip() or f"http://127.0.0.1:{data.get('port') or DEFAULT_PORT}/"
        parsed = urllib.parse.urlsplit(url)
        if parsed.hostname not in LOOPBACK_HOSTS:
            raise WebError(
                f"{path} points at {parsed.hostname}, not a loopback address"
            )
        self.host = parsed.hostname
        self.port = parsed.port or DEFAULT_PORT
        self.unix_socket = data.get("unix_socket") or ""
        self.pid = data.get("pid")
        self.app = data.get("app") or {}

    @classmethod
    def load(cls, path):
        try:
            with open(path) as f:
                data = json.load(f)
        except FileNotFoundError:
            raise WebError(
                f"no Web XRSim endpoint: {path} does not exist. Start your app with XRSIM_WEB_VIEWER=1."
            ) from None
        except (OSError, ValueError) as e:
            raise WebError(f"cannot read {path}: {e}") from None
        return cls(path, data)

    def page_url(self):
        host = f"[{self.host}]" if ":" in self.host else self.host
        return f"http://{host}:{self.port}/#token={urllib.parse.quote(self.token)}"

    def pid_running(self):
        return self.pid is None or os.path.exists(f"/proc/{self.pid}")


class Client:
    def __init__(self, session, timeout=10.0):
        self.session = session
        self.timeout = timeout

    def _connection(self):
        if self.session.unix_socket and os.path.exists(self.session.unix_socket):
            return UnixHTTPConnection(self.session.unix_socket, self.timeout)
        return http.client.HTTPConnection(
            self.session.host, self.session.port, timeout=self.timeout
        )

    def request(self, method, path, body=None):
        """Returns (status, headers, body bytes)."""
        headers = {"X-XRSim-Token": self.session.token, "Host": "127.0.0.1"}
        payload = None
        if body is not None:
            payload = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        conn = self._connection()
        try:
            conn.request(method, path, body=payload, headers=headers)
            response = conn.getresponse()
            return response.status, response.headers, response.read()
        except OSError as e:
            alive = (
                ""
                if self.session.pid_running()
                else f" (pid {self.session.pid} is not running)"
            )
            raise WebError(
                f"the Web XRSim endpoint did not answer{alive}: {e}"
            ) from None
        finally:
            conn.close()

    def json(self, method, path, body=None):
        status, _, data = self.request(method, path, body)
        try:
            parsed = json.loads(data or b"{}")
        except ValueError:
            raise WebError(f"{method} {path}: HTTP {status}, not JSON") from None
        if status == 401:
            raise WebError(
                "the endpoint rejected the token; the app restarted with a new one"
            )
        if status >= 400:
            raise WebError(
                f"{method} {path}: HTTP {status} {parsed.get('error', '')}".rstrip()
            )
        return parsed

    def frame_counter(self):
        try:
            counter = (self.json("GET", "/state").get("frame") or {}).get("counter")
        except WebError:
            return None
        return counter if type(counter) is int else None

    def press(self, hand, button, hold_s, min_frames=2, frame_wait_s=5.0):
        self.json("POST", "/input", button_input(hand, button, True))
        start = self.frame_counter()
        time.sleep(hold_s)
        end = self.frame_counter()
        deadline = time.monotonic() + frame_wait_s
        while True:
            start = end if start is None else start
            # The counter starts over when the app restarts; that counts as 0.
            held = (
                max(0, end - start) if start is not None and end is not None else None
            )
            if (held or 0) >= min_frames or time.monotonic() >= deadline:
                break
            time.sleep(0.025)
            end = self.frame_counter()
        released = self.json("POST", "/input", button_input(hand, button, False))
        return held, released


def button_input(hand, button, pressed):
    value = (1.0 if pressed else 0.0) if button in ANALOG_BUTTONS else pressed
    return {"source": "xrsim", "controller": {"hand": hand, button: value}}


def cmd_status(client, args):
    deadline = time.monotonic() + args.wait
    while True:
        hello = client.json("GET", "/hello")
        running = (hello.get("session") or {}).get("running")
        if running or time.monotonic() >= deadline:
            break
        time.sleep(0.5)
    if args.json:
        print(json.dumps({"page_url": client.session.page_url(), **hello}, indent=2))
    else:
        frame = hello.get("frame") or {}
        app = hello.get("app") or client.session.app
        session = hello.get("session") or {}
        print(f"page:     {client.session.page_url()}")
        print(
            f"endpoint: {hello.get('endpoint', '?')} {hello.get('endpoint_version', '')}".rstrip()
        )
        print(f"app:      {app.get('name', '?')}")
        print(
            f"session:  {session.get('state', '?')}{' (running)' if session.get('running') else ''}"
        )
        if frame:
            print(
                f"frame:    {frame.get('width')}x{frame.get('height')} #{frame.get('counter')}"
                f" at {frame.get('fps') or 0:.1f} fps"
            )
    if args.wait and not (hello.get("session") or {}).get("running"):
        raise WebError(f"the OpenXR session is not running after {args.wait:g}s")


def cmd_frame(client, args):
    if os.path.exists(args.output) and not args.overwrite:
        raise WebError(f"{args.output} exists; pass --overwrite")
    query = {"max_dim": args.max_dim, "quality": args.quality}
    if args.after is not None:
        query["after"] = args.after
    status, headers, data = client.request(
        "GET", "/frame?" + urllib.parse.urlencode(query)
    )
    if status != 200:
        raise WebError(
            f"GET /frame: HTTP {status} {data[:200].decode(errors='replace')}"
        )
    tmp = args.output + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, args.output)
    print(
        f"saved {args.output}: {headers.get('X-Frame-Width')}x{headers.get('X-Frame-Height')}"
        f" frame #{headers.get('X-Frame-Counter')}"
    )


def print_head(response):
    head = response.get("head") or {}
    if head:
        pos = ", ".join(f"{v:.2f}" for v in head.get("position") or [])
        print(
            f"head: position [{pos}] yaw {head.get('yaw_deg', 0):.1f} pitch {head.get('pitch_deg', 0):.1f}"
        )


def cmd_look(client, args):
    print_head(
        client.json(
            "POST",
            "/input",
            {"source": "xrsim", "look": {"yaw_deg": args.yaw, "pitch_deg": args.pitch}},
        )
    )


def cmd_move(client, args):
    move = {"forward_m": args.forward, "right_m": args.right, "up_m": args.up}
    print_head(client.json("POST", "/input", {"source": "xrsim", "move": move}))


def cmd_press(client, args):
    held, released = client.press(args.hand, args.button, args.hold_ms / 1000.0)
    frames = f" for {held} app frames" if held is not None else ""
    print(f"pressed {args.hand} {args.button}{frames}")
    print_head(released)


def cmd_reset(client, args):
    print_head(client.json("POST", "/input", {"source": "xrsim", "reset": True}))


def cmd_note(client, args):
    note = {"kind": "note", "name": args.name, "detail": args.text, "source": "agent"}
    response = client.json("POST", "/events", note)
    print(f"note #{response.get('seq')} added")


def cmd_events(client, args):
    since = args.since
    while True:
        page = client.json("GET", f"/events?since={since}&limit={args.limit}")
        for event in page.get("events", []):
            print(json.dumps(event) if args.json else format_event(event), flush=True)
        since = page.get("next", since)
        if not args.follow:
            return
        time.sleep(1.0)


def format_event(event):
    ok = {True: " ok", False: " FAILED"}.get(event.get("ok"), "")
    detail = f": {event['detail']}" if event.get("detail") else ""
    return f"#{event.get('seq')} [{event.get('source')}] {event.get('kind')} {event.get('name')}{ok}{detail}"


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="xrsim_web.py", description=__doc__.split("\n\n")[0]
    )
    parser.add_argument("--session-file", default=default_session_file())
    parser.add_argument(
        "--timeout", type=float, default=10.0, help="per-request timeout in seconds"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser(
        "status", help="page link, app, OpenXR session state and frame stats"
    )
    p.add_argument(
        "--wait",
        type=float,
        default=0,
        help="wait up to S seconds for the session to run",
    )
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("frame", help="save the latest frame (left eye) as JPEG")
    p.add_argument("--output", "-o", default="frame.jpg")
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--max-dim", type=int, default=1024)
    p.add_argument("--quality", type=int, default=80)
    p.add_argument("--after", type=int, help="wait for a frame newer than this counter")
    p.set_defaults(func=cmd_frame)

    p = sub.add_parser(
        "look", help="turn the head (positive yaw turns left, positive pitch looks up)"
    )
    p.add_argument("--yaw", type=float, default=0.0)
    p.add_argument("--pitch", type=float, default=0.0)
    p.set_defaults(func=cmd_look)

    p = sub.add_parser("move", help="move the head, relative to its yaw, in metres")
    p.add_argument("--forward", type=float, default=0.0)
    p.add_argument("--right", type=float, default=0.0)
    p.add_argument("--up", type=float, default=0.0)
    p.set_defaults(func=cmd_move)

    p = sub.add_parser("press", help="press and release a Touch controller button")
    p.add_argument("button", choices=BUTTONS)
    p.add_argument("--hand", choices=("left", "right"), default="right")
    p.add_argument(
        "--hold-ms", type=int, default=300, help="at least this long and two app frames"
    )
    p.set_defaults(func=cmd_press)

    p = sub.add_parser(
        "reset", help="put the head and controllers back at their start poses"
    )
    p.set_defaults(func=cmd_reset)

    p = sub.add_parser("note", help="add a note to the activity feed the page shows")
    p.add_argument("text")
    p.add_argument("--name", default="note")
    p.set_defaults(func=cmd_note)

    p = sub.add_parser("events", help="print the activity feed")
    p.add_argument("--since", type=int, default=0)
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--follow", "-f", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_events)
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        client = Client(Session.load(args.session_file), timeout=args.timeout)
        args.func(client, args)
    except WebError as e:
        print(f"xrsim_web.py: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
