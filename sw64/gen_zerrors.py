#!/usr/bin/env python3
"""Rewrite the values in zerrors_linux_sw64.go from the host C headers."""
import os
import re
import subprocess
import sys
import tempfile

GO = sys.argv[1] if len(sys.argv) > 1 else "unix/zerrors_linux_sw64.go"
C_SRC = tempfile.mktemp(suffix=".c")
C_BIN = tempfile.mktemp(suffix=".bin")

INCLUDES = r"""
#include <stdio.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <termios.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/mman.h>
#include <sys/uio.h>
#include <sys/resource.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <netinet/udp.h>
#include <net/if.h>
#include <linux/fs.h>
#include <linux/filter.h>
#include <linux/sockios.h>
#include <linux/keyctl.h>
#include <linux/random.h>
#include <linux/capability.h>
#include <linux/mman.h>
#include <linux/netlink.h>
#include <linux/rtnetlink.h>
#include <linux/seccomp.h>
#include <linux/serial.h>
#include <linux/if_packet.h>
#include <linux/if_ether.h>
#include <sys/inotify.h>
#include <sys/eventfd.h>
#include <sys/epoll.h>
#include <sys/signalfd.h>
#include <sys/timerfd.h>
#include <sys/prctl.h>
#include <sys/vfs.h>
#include <linux/hidraw.h>
#include <linux/rtc.h>
#include <linux/watchdog.h>
#include <linux/blkpg.h>
#include <linux/ethtool.h>
#include <linux/perf_event.h>
#include <linux/memfd.h>
#include <linux/dqblk_xfs.h>
#include <linux/bpf.h>
#include <linux/if_alg.h>
#include <linux/if_bridge.h>
#include <asm/ioctls.h>
"""

text = open(GO).read()
lines = text.split("\n")
names = []
seen = set()
for ln in lines:
    m = re.match(r"^\s+([A-Za-z_]\w*)\s*=", ln)
    if m and m.group(1) not in seen:
        seen.add(m.group(1))
        names.append(m.group(1))

print("constants found:", len(names))
active = list(names)
for _ in range(40):
    body = ["#define P(x) do { printf(\"%s %lld\\n\", #x, (long long)(x)); } while (0)"]
    body.append("int main(void){")
    for n in active:
        body.append("P(%s);" % n)
    body.append("return 0;}")
    src = INCLUDES + "\n".join(body) + "\n"
    open(C_SRC, "w").write(src)
    p = subprocess.run(["gcc", "-w", "-o", C_BIN, C_SRC], capture_output=True, text=True)
    if p.returncode == 0:
        break
    err = p.stderr
    bad = set(re.findall(r"[‘'](\w+)[’'] undeclared", err))
    if not bad:
        bad = set(re.findall(r"\|\s*P\((\w+)\);", err))
    if not bad:
        print("unresolved compile error:\n", err[:800])
        sys.exit(1)
    before = len(active)
    active = [n for n in active if n not in bad]
    print("dropped %d undeclared, %d left" % (before - len(active), len(active)))

out = subprocess.run([C_BIN], capture_output=True, text=True).stdout
for f in (C_SRC, C_BIN):
    try:
        os.unlink(f)
    except OSError:
        pass
real = {}
for ln in out.splitlines():
    parts = ln.split()
    if len(parts) == 2:
        try:
            real[parts[0]] = int(parts[1])
        except ValueError:
            pass
print("resolved values:", len(real))

changed = []
missing = []
new_lines = []
for ln in lines:
    m = re.match(r"^(\s+)([A-Za-z_]\w*)(\s*=\s*)([^/\s]+)(.*)$", ln)
    if not m:
        new_lines.append(ln)
        continue
    indent, name, eq, val, rest = m.groups()
    if name in real:
        MASK = 0xFFFFFFFFFFFFFFFF
        want = real[name] & MASK
        try:
            have = int(val, 0) & MASK
        except ValueError:
            have = None
        if have != want:
            changed.append((name, val, hex(want)))
            new_lines.append("%s%s%s%s%s" % (indent, name, eq, hex(want), rest))
            continue
    elif name not in real:
        # not resolvable via headers: leave as is
        missing.append(name)
    new_lines.append(ln)

open(GO, "w").write("\n".join(new_lines))
print("changed:", len(changed))
for c in changed[:25]:
    print("  %-32s %s -> %s" % c)
print("unresolved (left untouched):", len(missing))
print("  " + ", ".join(missing[:20]))
