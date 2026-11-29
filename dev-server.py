#!/usr/bin/env python3
"""TIGHC Website — local dev server.

Serves this folder the way GitHub Pages does. DEV_MODE is forced on by
default: it writes dev-config.js (gitignored, never deployed) so
profiles.js/changelogs.js/versions.js fetch Engine/Profiles/Website content
from the sibling checkouts next to this one (../Engine, ../Profiles) instead
of GitHub - so local edits to those repos' CHANGELOG.md/VERSION.md/profiles
show up here without pushing first - and sets window.TIGHC_DEV, which assets/site-banners.js uses to show the dev banner. Pass --no-dev-mode to fetch from GitHub instead, matching
production (the banner then stays hidden, since dev-config.js is never
written).

The committed files are the live site's (only main is published, on GitHub Pages), so they carry
no noindex and robots.txt advertises the sitemap. A local copy must never be indexed, so this
server sends "X-Robots-Tag: noindex, nofollow" on every response, adds <meta name="robots"> to
every page, and serves its own robots.txt that allows crawling (so crawlers can see the noindex)
but leaves out the Sitemap line.

Pass --lan to listen on all interfaces (0.0.0.0) instead of 127.0.0.1 only, so phones and other
devices on your network can open it; the URLs to use are printed at startup.
"""
import http.server
import json
import os
import platform
import re
import socketserver
import subprocess
import sys

WEB_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(WEB_DIR)
SIBLINGS = {
    "engine": os.path.join(PARENT_DIR, "Engine"),
    "profiles": os.path.join(PARENT_DIR, "Profiles"),
    "website": WEB_DIR,
}


# translate_path() must return a filesystem path; this one never exists, so a
# rejected request falls through to the normal 404 handling.
REJECTED_PATH = os.path.join(WEB_DIR, ".dev-server-rejected-path")

NOINDEX = "noindex, nofollow"
LOCAL_ROBOTS = (
    "# A local copy of the TIGHC website. Every response here sends noindex, nofollow,\n"
    "# so crawling is allowed (crawlers need to see that) but no sitemap is advertised.\n"
    "User-agent: *\n"
    "Allow: /\n"
)


def add_noindex_meta(body):
    """Put <meta name="robots" content="noindex, nofollow"> at the top of an HTML page's <head>."""
    return re.sub(rb"<head>", b'<head>\n<meta name="robots" content="' + NOINDEX.encode() + b'">', body, count=1, flags=re.I)


def lan_addresses():
    """This machine's IPv4 addresses, minus loopback (ipconfig on Windows, ifconfig on macOS, hostname -I on Linux)."""
    system = platform.system()
    if system == "Windows":
        cmd, pattern = ["ipconfig"], r"IPv4[^:]*:\s*([0-9.]+)"
    elif system == "Darwin":
        cmd, pattern = ["ifconfig"], r"inet ([0-9.]+)"
    else:
        cmd, pattern = ["hostname", "-I"], r"(\d+\.\d+\.\d+\.\d+)"
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [ip for ip in dict.fromkeys(re.findall(pattern, out)) if not ip.startswith("127.")]


def resolve_sibling_path(real_dir, rest):
    """Map the part of a /dev-sibling/<key>/... URL after the prefix onto a
    file inside real_dir. Returns None if the resolved path would land
    outside real_dir (".." segments, absolute paths, symlinks pointing out),
    so the dev server can never be used to read arbitrary local files."""
    base = os.path.realpath(real_dir)
    if not rest:
        return base
    candidate = os.path.realpath(os.path.join(base, *rest.split("/")))
    try:
        inside = os.path.commonpath([base, candidate]) == base
    except ValueError:  # different drives on Windows
        inside = False
    return candidate if inside else None


def parse_args(argv):
    port = 8000
    dev_mode = True
    host = "127.0.0.1"
    for a in argv:
        if a == "--no-dev-mode":
            dev_mode = False
        elif a == "--lan":
            host = "0.0.0.0"
        elif a.isdigit():
            port = int(a)
        else:
            print("Unknown option: %s" % a, file=sys.stderr)
            sys.exit(1)
    return port, dev_mode, host


def write_dev_config(dev_mode, port):
    path = os.path.join(WEB_DIR, "dev-config.js")
    if not dev_mode:
        if os.path.exists(path):
            os.remove(path)
        return
    lines = [
        "// Written by dev-server.py at startup - gitignored, never deployed.",
        "window.TIGHC_DEV = {",
        "  repos: {",
        "    engine: '/dev-sibling/engine',",
        "    profiles: '/dev-sibling/profiles',",
        "    website: '/dev-sibling/website'",
        "  },",
        "  profilesApi: '/dev-api/profiles-contents',",
        "  port: %d" % port,
        "};",
        "console.log('[TIGHC dev mode] Engine/Profiles/Website content is loaded from local sibling checkouts, not GitHub.');",
    ]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


class DevHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".webmanifest": "application/manifest+json",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def end_headers(self):
        # A local copy is never indexed, whatever it serves (pages, files, errors).
        self.send_header("X-Robots-Tag", NOINDEX)
        super().end_headers()

    def send_bytes(self, code, body, content_type):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def translate_path(self, path):
        path = path.split("?", 1)[0].split("#", 1)[0]
        for key, real_dir in SIBLINGS.items():
            prefix = "/dev-sibling/" + key
            if path == prefix or path.startswith(prefix + "/"):
                rest = path[len(prefix):].lstrip("/")
                resolved = resolve_sibling_path(real_dir, rest)
                # Anything that would escape the sibling checkout (e.g. a raw
                # "/dev-sibling/engine/../../secret" request) is answered as a
                # plain 404 instead of being served.
                return resolved if resolved is not None else REJECTED_PATH
        translated = super().translate_path(path)
        # Pretty URLs: GitHub Pages serves /foo from foo.html - match that
        # here so /engine, /profiles, /changelogs, /releases, etc. all work
        # the same locally as they do in production, instead of 404ing
        # (SimpleHTTPRequestHandler has no extension-optional resolution
        # of its own). Folder-based hubs like /guides and /legal already
        # work via the normal directory + trailing-slash-redirect behavior,
        # since there's no same-named guides.html/legal.html to prefer.
        if not path.endswith("/"):
            with_html = translated + ".html"
            if os.path.isfile(with_html):
                return with_html
        return translated

    def send_error(self, code, message=None, explain=None):
        # GitHub Pages serves 404.html for any missing path in production;
        # SimpleHTTPRequestHandler has no equivalent, so without this a 404
        # locally looks nothing like what visitors actually see.
        if code == 404:
            not_found = os.path.join(WEB_DIR, "404.html")
            if os.path.isfile(not_found):
                with open(not_found, "rb") as f:
                    body = add_noindex_meta(f.read())
                self.send_bytes(404, body, "text/html; charset=utf-8")
                return
        super().send_error(code, message, explain)

    def do_GET(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        if path == "/dev-api/profiles-contents":
            return self.serve_profiles_contents()
        if path == "/robots.txt":
            return self.send_bytes(200, LOCAL_ROBOTS.encode("utf-8"), "text/plain; charset=utf-8")
        page = self.html_file(path)
        if page:
            with open(page, "rb") as f:
                body = add_noindex_meta(f.read())
            return self.send_bytes(200, body, "text/html; charset=utf-8")
        return super().do_GET()

    def html_file(self, path):
        """The HTML file a GET for path serves, or None (directories without a trailing slash
        are left to the normal redirect)."""
        fs_path = self.translate_path(path)
        if os.path.isdir(fs_path):
            if not path.endswith("/"):
                return None
            fs_path = os.path.join(fs_path, "index.html")
        return fs_path if fs_path.endswith(".html") and os.path.isfile(fs_path) else None

    def serve_profiles_contents(self):
        profiles_dir = SIBLINGS["profiles"]
        entries = []
        if os.path.isdir(profiles_dir):
            for name in sorted(os.listdir(profiles_dir)):
                full = os.path.join(profiles_dir, name)
                if os.path.isdir(full) and not name.startswith(".") and name != "assets":
                    entries.append({"type": "dir", "name": name})
        body = json.dumps(entries).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main():
    port, dev_mode, host = parse_args(sys.argv[1:])
    write_dev_config(dev_mode, port)

    print("TIGHC Website running at http://127.0.0.1:%d" % port)
    if host == "0.0.0.0":
        ips = lan_addresses()
        if ips:
            print("On your local network (--lan), open one of these on the other device:")
            for ip in ips:
                print("  http://%s:%d" % (ip, port))
        else:
            print("Listening on all interfaces (--lan), but no LAN IPv4 address was found.")
    print("This local copy sends noindex, nofollow on every response, and its robots.txt has no sitemap.")
    if dev_mode:
        print("DEV_MODE forced on for this run - Engine/Profiles/Website content is served")
        print("from %s instead of GitHub." % PARENT_DIR)
        print("Pass --no-dev-mode to fetch from GitHub instead, matching production.")
        for key in ("engine", "profiles"):
            if not os.path.isdir(SIBLINGS[key]):
                print("Note: %s not found next to Website/ - %s content will 404 locally." % (SIBLINGS[key], key))
    else:
        print("DEV_MODE off for this run - Engine/Profiles/Website content is fetched live from GitHub, same as production.")

    with socketserver.TCPServer((host, port), DevHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
