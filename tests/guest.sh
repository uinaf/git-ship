#!/bin/bash
# Prove a checkout on a throwaway Debian 12 x86_64 machine, as root:
#   tests/guest.sh fetch   download and verify the pinned tools (needs the network)
#   tests/guest.sh prove   build and test offline as an unprivileged user
# Destroy the machine afterwards. Don't run this on a machine you keep.
set -euo pipefail

BLOOD=0.0.19 GH=2.108.0 GLAB=1.141.0
WORK=/srv/git-ship

fetch() {
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq --no-install-recommends ca-certificates curl git openssl procps python3 util-linux >/dev/null
  curl -fsSL https://apt.llvm.org/llvm-snapshot.gpg.key -o /etc/apt/trusted.gpg.d/llvm.asc
  echo "deb http://apt.llvm.org/bookworm/ llvm-toolchain-bookworm-19 main" >/etc/apt/sources.list.d/llvm.list
  apt-get update -qq
  apt-get install -y -qq --no-install-recommends clang-19 lld-19 >/dev/null
  mkdir -p /opt/dl /opt/blood
  cd /opt/dl
  curl -fsSLO "https://github.com/anomalyco/blood/releases/download/v$BLOOD/blood-$BLOOD-linux-x86_64.tar.gz"
  curl -fsSLO "https://github.com/cli/cli/releases/download/v$GH/gh_${GH}_linux_amd64.deb"
  curl -fsSLO "https://gitlab.com/gitlab-org/cli/-/releases/v$GLAB/downloads/glab_${GLAB}_linux_amd64.deb"
  sha256sum -c - <<SUMS
1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8  blood-$BLOOD-linux-x86_64.tar.gz
76a64c047e63e296c7dc193ec56918dd852b6da8f1dbeeab5e60eb1faed01b7f  gh_${GH}_linux_amd64.deb
c9891fa7d9a5c8a68dfc5e2434f0dac48351ac2b7bfd4b00a4d7a5538bae5ed9  glab_${GLAB}_linux_amd64.deb
SUMS
  tar xzf "blood-$BLOOD-linux-x86_64.tar.gz" -C /opt/blood
  dpkg -i ./*.deb >/dev/null
  id lab >/dev/null 2>&1 || useradd -m lab
  rm -rf "$WORK"
  cp -r "$1" "$WORK"
  (cd "$WORK" && HOME=/home/lab /opt/blood/blood pkg fetch)
  chown -R lab "$WORK" /home/lab
}

# Runs a command as "lab" with no network but loopback, a clean environment, limits and a deadline.
# LEAK=route keeps the machine's network and LEAK=credential plants a fake token. Both must be refused.
inside() {
  local net=(--net) plant=()
  [ "${LEAK:-}" = route ] && net=()
  [ "${LEAK:-}" = credential ] && plant=(GH_TOKEN=synthetic)
  unshare "${net[@]}" --pid --fork --kill-child --mount-proc bash -c '
    set -e
    if [ "$1" = isolated ]; then
      echo 443 >/proc/sys/net/ipv4/ip_unprivileged_port_start
      python3 -I -c "
import fcntl, socket, struct
s = socket.socket()
flags = struct.unpack(\"16sH14x\", fcntl.ioctl(s, 0x8913, struct.pack(\"16sH14x\", b\"lo\", 0)))[1]
fcntl.ioctl(s, 0x8914, struct.pack(\"16sH14x\", b\"lo\", flags | 1))"
    fi
    shift
    ulimit -u 4096 -f 4194304
    exec timeout --kill-after=10 20m setpriv --reuid lab --regid lab --clear-groups --bounding-set=-all --inh-caps=-all --ambient-caps=-all --no-new-privs -- \
      env -i HOME=/home/lab PATH=/opt/blood:/usr/bin:/bin LANG=C.UTF-8 BLOOD_CC=clang-19 BLOOD_CPU=generic "$@"
  ' _ "$([ ${#net[@]} -gt 0 ] && echo isolated || echo open)" "${plant[@]}" python3 -I tests/guard.py "$@"
}

refused() {
  if out=$(LEAK=$1 inside echo started 2>&1) || [[ $out == *started* ]] || [[ $out != *"$2"* ]]; then
    echo "the guard let a $1 through: $out" >&2
    exit 1
  fi
  echo "refused a leaked $1"
}

prove() {
  cd "$WORK"
  refused route "network route"
  refused credential 'credential in $GH_TOKEN'
  inside sh -c 'export HOME=$(mktemp -d); gh --version | head -1; glab --version'
  inside sh -c 'blood check && blood test | tail -1 && blood build -o dist/git-ship'
  inside python3 -I tests/lab.py dist/git-ship
  inside python3 -I tests/lab.py dist/git-ship --clients
  inside python3 -I tests/mutants.py
  sha256sum dist/git-ship
}

case "${1:-}" in
  fetch) fetch "$(cd "$(dirname "$0")/.." && pwd)" ;;
  prove) prove ;;
  *) sed -n '2,5p' "$0" >&2; exit 2 ;;
esac
