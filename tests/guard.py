"""Refuse to run git-ship's tests where they could reach a real forge: tests/guard.py <command...>

Checks for a way out of this machine, for credentials and for root, then becomes the command.
"""
import os, sys

SECRET_FILES = (".netrc", ".git-credentials", ".config/git/credentials", ".config/gh/hosts.yml", ".config/glab-cli/config.yml", ".ssh", ".aws", ".docker/config.json", ".npmrc")
SOCKETS = ("/var/run/docker.sock", "/run/docker.sock", "/run/containerd/containerd.sock")


def lines(path):
    try:
        with open(path) as f:
            return f.read().splitlines()
    except FileNotFoundError:
        return []


def leaks():
    if not os.path.exists("/proc/net/dev"):
        yield "cannot read the network state; this needs Linux"
    for line in lines("/proc/net/dev")[2:]:
        name = line.split(":")[0].strip()
        if name != "lo":
            yield f"network interface {name}"
    for line in lines("/proc/net/route")[1:] + [r for r in lines("/proc/net/ipv6_route")]:
        name = line.split()[0] if "\t" in line else line.split()[-1]
        if name != "lo":
            yield f"network route through {name}"
    for key in os.environ:
        if any(word in key.upper() for word in ("TOKEN", "SECRET", "PASSWORD", "CREDENTIAL", "API_KEY")) or key == "SSH_AUTH_SOCK":
            yield f"credential in ${key}"
    for name in SECRET_FILES:
        if os.path.exists(os.path.join(os.path.expanduser("~"), name)):
            yield f"credential file ~/{name}"
    for path in SOCKETS:
        if os.path.exists(path):
            yield f"container socket {path}"
    if os.geteuid() == 0:
        yield "running as root"


found = sorted(set(leaks()))
if found:
    sys.exit("guard: refusing to start\n" + "\n".join(f"  - {x}" for x in found))
if len(sys.argv) < 2:
    sys.exit("guard: want a command")
os.execvp(sys.argv[1], sys.argv[1:])
