#!/usr/bin/python3
"""Catch Me v3 instructor setup. Run once per Ubuntu VM with sudo."""
import getpass
import ipaddress
import json
import os
from pathlib import Path
import pwd
import secrets
import shlex
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time

# Box n sends to the preceding box. The first box sends directly to Kali.
HOPS = {1: ("TCP", 9001), 2: ("ICMP", 0), 3: ("TCP", 9001),
        4: ("UDP", 9002), 5: ("TCP", 9001)}
WORDS = ("bird blue boat book cake camp card city clay club coat code coin desk door "
         "drum duck dust east echo farm fern file fire fish flag flow foam frog game "
         "gate glow gold grid hand haze hill home hunt iron isle jazz jump lake lamp "
         "land leaf lens lift link lion list lock loop luck mail moon moss nest note "
         "path pine play pond port rain reed ring road rock rose sand ship snow song "
         "star step team tent tide tree wave west wind wire wood yard zone").split()
RUNTIME = Path("/run/catchme-v3")
UNIT = "catchme-v3"
STATUS = Path("/run/catchme-v3-result/first.txt")
SELF = Path(__file__).resolve()


def command(args, **kw):
    result = subprocess.run(args, capture_output=True, text=True, **kw)
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip() or f"exit {result.returncode}"
        raise RuntimeError(f"{args[0]}: {detail.splitlines()[-1]}")
    return result.stdout


def atomic(path, data, mode=0o600):
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w") as out:
            out.write(data)
            os.fchmod(out.fileno(), mode)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def write_for(user, path, content):
    account = pwd.getpwnam(user)
    child = os.fork()
    if child == 0:
        try:
            os.initgroups(user, account.pw_gid)
            os.setgid(account.pw_gid)
            os.setuid(account.pw_uid)
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic(path, content)
        except OSError as exc:
            os.write(2, f"{path}: {exc}\n".encode())
            os._exit(1)
        os._exit(0)
    if os.waitpid(child, 0)[1]:
        raise RuntimeError(f"could not write {path} as {user}")


def signed_in():
    name = os.environ.get("SUDO_USER")
    if not name or name == "root":
        name = os.getlogin()
    return pwd.getpwnam(name)


def desktop(account):
    base = Path(account.pw_dir)
    if shutil.which("xdg-user-dir"):
        result = command(["runuser", "-u", account.pw_name, "--", "env",
                          f"HOME={base}", "xdg-user-dir", "DESKTOP"]).strip()
        if Path(result).is_absolute() and Path(result) != base:
            return Path(result)
    return base / "Desktop"


def ensure_account(box):
    state = Path("/var/lib/catchme-v3")
    state.mkdir(mode=0o700, exist_ok=True)
    record = state / f"box-{box}.json"
    if record.exists():
        info = json.loads(record.read_text())
    else:
        name = f"runner{box}{secrets.token_hex(2)}"
        try:
            pwd.getpwnam(name)
        except KeyError:
            pass
        else:
            raise RuntimeError("generated username already exists; rerun setup")
        info = dict(user=name, password="".join(secrets.SystemRandom().sample(WORDS, 3)),
                    flag=f"pps{{{box}x3_{name}_ssh:22_{secrets.token_hex(3)}}}")
        atomic(record, json.dumps(info))
    user = info["user"]
    try:
        account = pwd.getpwnam(user)
    except KeyError:
        command(["useradd", "-m", "-s", "/bin/bash", user])
        account = pwd.getpwnam(user)
    command(["chpasswd"], input=f"{user}:{info['password']}\n")
    rule = Path("/etc/sudoers.d") / f"90-catchme-{user}"
    atomic(rule, f"{user} ALL=(ALL:ALL) NOPASSWD:ALL\n", 0o440)
    command(["visudo", "-cf", str(rule)])
    path = Path(account.pw_dir) / "Desktop" / (info["flag"] + ".txt")
    write_for(user, path, info["flag"] + "\n")
    return info, path


def enable_capture():
    missing = [pkg for pkg, tool in (("openssh-server", "sshd"), ("tcpdump", "tcpdump"),
                                      ("sudo", "sudo"), ("openssh-client", "ssh")) if not shutil.which(tool)]
    if missing:
        print("Installing " + ", ".join(missing), flush=True)
        command(["apt-get", "update", "-q"], timeout=180)
        command(["apt-get", "install", "-y", *missing], timeout=240)
    # Put global settings before Includes/Match blocks; sshd uses first values.
    config = Path("/etc/ssh/sshd_config")
    original = config.read_text()
    prefix = "Port 22\nPasswordAuthentication yes\nAllowTcpForwarding yes\n"
    if not original.startswith(prefix):
        atomic(config, prefix + original, config.stat().st_mode & 0o777)
    Path("/run/sshd").mkdir(mode=0o755, exist_ok=True)
    try:
        command(["sshd", "-t"])
    except Exception:
        if not original.startswith(prefix):
            atomic(config, original, config.stat().st_mode & 0o777)
        raise
    command(["systemctl", "enable", "--now", "ssh"])
    command(["systemctl", "restart", "ssh"])


def validate_login(info, iface, flag_path):
    # Exercise the same non-PTY password login used by the lesson. The
    # generated password is only in the child environment and never in argv.
    with tempfile.TemporaryDirectory() as directory:
        helper = Path(directory) / "askpass"
        atomic(helper, '#!/bin/sh\nprintf "%s\\n" "$CATCHME_LOGIN"\n', 0o700)
        result = command(["ssh", "-F", "/dev/null", "-T", "-p", "22",
                          "-o", "ConnectTimeout=4", "-o", "StrictHostKeyChecking=no",
                          "-o", "UserKnownHostsFile=/dev/null", "-o", "NumberOfPasswordPrompts=1",
                          "-o", "PreferredAuthentications=password", info["user"] + "@127.0.0.1",
                          "sudo -n tcpdump -d -i " + shlex.quote(iface) +
                          " 'not port 22' >/dev/null && cat " + shlex.quote(str(flag_path))],
                         env={**os.environ, "SSH_ASKPASS_REQUIRE":"force", "SSH_ASKPASS":str(helper),
                              "DISPLAY":":0", "CATCHME_LOGIN":info["password"]},
                         stdin=subprocess.DEVNULL, timeout=8)
    if result.strip() != info["flag"]:
        raise RuntimeError("flag readback did not match")


def listen(proto, port, bind=""):
    typ = socket.SOCK_STREAM if proto == "TCP" else socket.SOCK_DGRAM
    s = socket.socket(socket.AF_INET, typ)
    try:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((bind, port))
        if proto == "TCP":
            s.listen(5)
        return s
    except BaseException:
        s.close()
        raise


def receiver(s, proto):
    with s:
        while True:
            if proto == "UDP":
                data, peer = s.recvfrom(2048)
                if data.startswith(b"CATCH ME - BOX "):
                    s.sendto(b"Received\r\n", peer)
            else:
                conn, _ = s.accept()
                with conn:
                    conn.settimeout(25)
                    try:
                        with conn.makefile("rb") as file:
                            while line := file.readline(1024):
                                if line == b"\r\n":
                                    conn.sendall(b"Received\r\n")
                    except OSError:
                        pass


def echo_packet(body, ident, seq):
    head = struct.pack("!BBHHH", 8, 0, 0, ident, seq)
    raw = head + body
    total = sum(x[0] for x in struct.iter_unpack("!H", raw + b"\0" * (len(raw) % 2)))
    while total >> 16:
        total = (total & 65535) + (total >> 16)
    return struct.pack("!BBHHH", 8, 0, ~total & 65535, ident, seq) + body


def send_icmp(dst, data):
    ident, seq = secrets.randbits(16), secrets.randbits(16)
    with socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP) as s:
        s.sendto(echo_packet(data, ident, seq), (dst, 0))
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            s.settimeout(max(0.01, deadline - time.monotonic()))
            packet, peer = s.recvfrom(65535)
            offset = (packet[0] & 15) * 4
            if (peer[0] == dst and packet[offset] == 0 and
                    packet[offset+4:offset+8] == struct.pack("!HH", ident, seq)
                    and packet[offset+8:] == data):
                return
        raise TimeoutError("no matching echo reply")


def transmit(cfg, report, interval=10):
    box, dst = cfg["box"], cfg["destination"]
    proto, port = HOPS[box]
    body = (f"CATCH ME - BOX {box}\r\nHost: {cfg['host']}\r\n"
            f"Username: {cfg['user']}\r\nPassword: {cfg['password']}\r\n\r\n").encode()
    while True:
        try:
            if proto == "TCP":
                with socket.create_connection((dst, port), timeout=3) as s:
                    with s.makefile("rb") as reader:
                        while True:
                            s.sendall(body)
                            if box != 1 and reader.readline(64) != b"Received\r\n":
                                raise OSError("missing receiver acknowledgment")
                            report("sent to Kali listener" if box == 1 else "receiver acknowledged")
                            time.sleep(interval)
            elif proto == "ICMP":
                send_icmp(dst, body)
                report("echo reply matched")
            else:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                    s.settimeout(3)
                    s.connect((dst, port))
                    s.send(body)
                    if s.recv(64) != b"Received\r\n":
                        raise OSError("missing UDP acknowledgment")
                report("receiver acknowledged")
        except OSError as exc:
            report(f"CHECK destination: {exc}; retrying every 10s")
        time.sleep(interval)


def worker():
    cfg = json.loads((Path(os.environ["CREDENTIALS_DIRECTORY"]) / "clue").read_text())
    box = cfg["box"]
    if box < 5:
        proto, port = HOPS[box+1]
        if proto != "ICMP":
            sock = listen(proto, port)
            threading.Thread(target=receiver, args=(sock, proto), daemon=True).start()
    def report(text):
        atomic(STATUS, text)
    transmit(cfg, report)


def launch(cfg):
    RUNTIME.mkdir(exist_ok=True, mode=0o755)
    worker_file = RUNTIME / "catchme.py"
    atomic(worker_file, SELF.read_text(), 0o644)
    config = RUNTIME / "config.json"
    atomic(config, json.dumps(cfg))
    subprocess.run(["systemctl", "stop", UNIT], capture_output=True)
    STATUS.unlink(missing_ok=True)
    cap = ["-p", "AmbientCapabilities=CAP_NET_RAW"] if cfg["box"] == 2 else []
    command(["systemd-run", "--quiet", "--collect", "--unit", UNIT, "--service-type=exec",
             "-p", "DynamicUser=yes", "-p", "RuntimeDirectory=catchme-v3-result",
             "-p", f"LoadCredential=clue:{config}", *cap,
             "/usr/bin/python3", "-I", str(worker_file), "--worker"])
    for _ in range(28):
        if STATUS.exists():
            return STATUS.read_text()
        time.sleep(0.25)
    raise RuntimeError("no sender status; inspect journalctl -u catchme-v3")


def main():
    if os.geteuid():
        raise SystemExit("Run with sudo.")
    owner = signed_in()
    while (choice := input("Box number [1-5]: ").strip()) not in ("1","2","3","4","5"):
        print("Enter 1 through 5.")
    box = int(choice)
    password = getpass.getpass("New ubuntu password: ")
    if not password or password.lower() == "password" or any(c in password for c in "\r\n:"):
        raise SystemExit("Use a nonblank password other than 'password', without a colon or newline.")
    command(["chpasswd"], input=f"ubuntu:{password}\n")
    del password
    checks = []
    try:
        enable_capture()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        checks.append(f"CHECK SSH setup: {exc}")
    info, flag_path = ensure_account(box)
    label = "Kali capture VM" if box == 1 else f"Box {box-1}"
    while True:
        try:
            dst = str(ipaddress.IPv4Address(input(f"{label} IPv4: ").strip()))
            break
        except ValueError:
            print("Enter the capture VM's IPv4 address.")
    route = json.loads(command(["ip", "-j", "-4", "route", "get", dst]))[0]
    host, iface = route["prefsrc"], route["dev"]
    try:
        validate_login(info, iface, flag_path)
        checks.append("SSH login, sudo tcpdump and flag: OK")
    except Exception as exc:
        checks.append(f"CHECK SSH/capture: {exc}")
    try:
        checks.append("Clue: " + launch(dict(box=box, destination=dst, host=host,
                                              user=info["user"], password=info["password"])))
    except Exception as exc:
        checks.append(f"CHECK sender: {exc}")
    proto, port = HOPS[box]
    where = {"TCP":"Follow TCP Stream", "UDP":"Follow UDP Stream", "ICMP":"Echo request > Data (ASCII)"}[proto]
    report = (f"Box {box}: {host}   Interface: {iface}\n"
              f"Capture on {label} ({dst}): {proto}{('/'+str(port)) if port else ''} > {where}\n"
              f"Username: {info['user']}\nPassword: {info['password']}\n"
              f"Flag: {info['flag']}\nFlag file: {flag_path}\n" + "\n".join(checks) + "\n")
    print(report, end="")
    note = desktop(owner) / f"CatchMe-Box-{box}.txt"
    write_for(owner.pw_name, note, report)
    if any("CHECK" in item for item in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--worker"]:
            worker()
        else:
            main()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        raise SystemExit(f"Setup: {exc}")
