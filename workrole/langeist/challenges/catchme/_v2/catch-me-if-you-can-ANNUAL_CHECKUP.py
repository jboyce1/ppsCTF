#!/usr/bin/env python3
"""One-run checkup for the Catch Me classroom materials.

Run from any directory with:
    python3 catch-me-if-you-can-ANNUAL_CHECKUP.py

On each prepared Ubuntu VM, start live mode with:
    sudo python3 catch-me-if-you-can-ANNUAL_CHECKUP.py --live

Enter this VM's box number and the same five IPs in box order when prompted.
Start all five within the live window.

The default mode is local and read-only. Live mode sends tagged packets and
temporarily uploads then removes an SFTP test file on Box 5. Both modes collect
all failures before exiting. No mode creates users or installs packages.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import hashlib
import io
import ipaddress
import os
import pathlib
import re
import socket
import struct
import subprocess
import tarfile
import tempfile
import threading
import time
import types
import warnings
from unittest import mock


HERE = pathlib.Path(__file__).resolve().parent
LESSON = HERE.parent.parent if HERE.name == "_v2" else HERE.parent
RESULTS = []


class ReviewNeeded(Exception):
    """The check needs a file or environment that is not available here."""


def check(label, function):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            detail = function()
    except ReviewNeeded as exc:
        RESULTS.append(("REVIEW", label, str(exc)))
    except BaseException as exc:
        RESULTS.append(("FAIL", label, f"{type(exc).__name__}: {exc}"))
    else:
        RESULTS.append(("PASS", label, detail or ""))


def review(label, detail):
    RESULTS.append(("REVIEW", label, detail))


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def source(filename):
    return (HERE / filename).read_text(encoding="utf-8")


def safe_load(filename):
    """Load functions and literal settings, without running a script's main body.

    This keeps the checkup usable without Paramiko, Scapy, Tk, root, or a
    network connection. Imports of those packages are intentionally omitted.
    """
    tree = ast.parse(source(filename), filename=filename)
    kept = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            kept.append(node)
        elif isinstance(node, ast.Import):
            names = [alias for alias in node.names
                     if alias.name.split(".")[0] not in {"paramiko", "scapy", "psutil", "tkinter"}]
            if names:
                kept.append(ast.Import(names=names))
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] not in {"paramiko", "scapy", "psutil", "tkinter"}:
                kept.append(node)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            try:
                ast.literal_eval(node.value)
            except (ValueError, TypeError, SyntaxError):
                # The ICMP interval message uses a literal padded with ljust.
                value = node.value
                if not (isinstance(value, ast.Call)
                        and isinstance(value.func, ast.Attribute)
                        and value.func.attr == "ljust"):
                    continue
                try:
                    ast.literal_eval(value.func.value)
                    for arg in value.args:
                        ast.literal_eval(arg)
                except (ValueError, TypeError, SyntaxError):
                    continue
            kept.append(node)
    module = types.ModuleType("checkup_" + filename.replace(".", "_"))
    module.__dict__["__file__"] = str(HERE / filename)
    module.__dict__["paramiko"] = types.SimpleNamespace(SFTPClient=object)
    ast.fix_missing_locations(tree)
    selected = ast.Module(body=kept, type_ignores=[])
    ast.fix_missing_locations(selected)
    exec(compile(selected, str(HERE / filename), "exec"), module.__dict__)
    return module


@contextlib.contextmanager
def replace(module, **values):
    old = {key: module.__dict__.get(key, None) for key in values}
    missing = {key for key in values if key not in module.__dict__}
    module.__dict__.update(values)
    try:
        yield
    finally:
        module.__dict__.update(old)
        for key in missing:
            module.__dict__.pop(key, None)


def check_syntax(filename):
    ast.parse(source(filename), filename=filename)


def check_archive():
    archive = HERE / "catchme_v2.tar.gz" if HERE.name == "_v2" else LESSON / "catchme.tar.gz"
    if not archive.is_file():
        raise ReviewNeeded("archive is absent; run in the source repository to check packaging")
    with tarfile.open(archive, "r:gz") as bundle:
        members = {pathlib.PurePosixPath(item.name).name: item
                   for item in bundle.getmembers() if item.isfile()}
        required = {path.name for path in HERE.glob("*.py")}
        required.add("catchme_instructions.txt")
        required.add("TEACHER_WALKTHROUGH.txt")
        absent = sorted(required - members.keys())
        changed = sorted(name for name in required & members.keys()
                         if bundle.extractfile(members[name]).read() != (HERE / name).read_bytes())
    require(not absent and not changed,
            f"missing from archive: {absent}; different from source: {changed}")


def check_named_files():
    notes = source("catchme_instructions.txt")
    named = set(re.findall(r"\b[A-Za-z_][A-Za-z_0-9-]*\.py\b", notes))
    missing = sorted(name for name in named if not (HERE / name).is_file())
    require(not missing, f"instruction filenames not present: {missing}")


def check_capture_filter():
    walkthrough = LESSON / "LANgeist-lesson-walkthrough.txt"
    if not walkthrough.is_file():
        raise ReviewNeeded("parent walkthrough is absent from this copy")
    notes = walkthrough.read_text(encoding="utf-8")
    broadcaster = safe_load("tcp_broadcast.py")
    require(not (broadcaster.DEST_PORT == 22 and "not port 22" in notes),
            "remote capture excludes TCP/22, the broadcaster's clue port")


def check_default_login_example():
    walkthrough = LESSON / "LANgeist-lesson-walkthrough.txt"
    if not walkthrough.is_file():
        raise ReviewNeeded("parent walkthrough is absent from this copy")
    notes = walkthrough.read_text(encoding="utf-8")
    require(not re.search(r"Username:\s*ubuntu\s*\nPassword:\s*password\b", notes),
            "walkthrough still gives ubuntu/password after setup now changes it")


def check_missing_fallback_import():
    text = source("icmp_single.py")
    require(not ("subprocess.run" in text and not re.search(
        r"^\s*import subprocess\b|^\s*from subprocess import\b", text, re.M)),
        "Scapy install fallback calls subprocess without importing it")


def check_entry_clue():
    broadcaster = safe_load("tcp_broadcast.py")
    require(not re.search(r"NEXT BOX:\s*\n", broadcaster.MESSAGE),
            "NEXT BOX is blank in tcp_broadcast.py")


def check_sender_settings(filename):
    module = safe_load(filename)
    target = getattr(module, "TARGET_IP", None)
    message = getattr(module, "MESSAGE", None)
    require(target is not None and message is not None,
            "TARGET_IP or MESSAGE is missing")
    try:
        ipaddress.ip_address(target)
    except ValueError:
        raise AssertionError(f"TARGET_IP is a placeholder: {target!r}") from None
    require("message here" not in message.lower() and "next hop here" not in message.lower(),
            "MESSAGE is still a placeholder")
    port = getattr(module, "PORT", None)
    require(port is None or 1 <= port <= 65535, f"invalid port: {port!r}")
    return f"target={target}, port={port or 'ICMP'}"


def check_user_helpers(user):
    for _ in range(30):
        require(bool(re.fullmatch(r"[a-z][a-z]+[1-9]", user.gen_username())),
                "generated username has unexpected format")
        password = user.gen_password()
        words = [password[index:index + 4] for index in (0, 4, 8)]
        require(len(password) == 12 and len(set(words)) == 3
                and all(word in user.FOUR_LETTER_WORDS for word in words),
                "generated password is not three distinct four-letter words")
        require(len(user.gen_flag_salt()) == 4, "flag salt length is wrong")
    require(user.resolve_port("22") == "22", "fixed port changed")
    require(22000 <= int(user.resolve_port("range")) <= 33000,
            "random port outside configured range")
    flag = user.make_flag_string("1", "3", "student", "ssh", "22")
    require(user.default_flag_filename(flag) == flag + ".txt", "flag filename changed")
    require(user.flag_file_content(flag) == flag + "\n", "flag content changed")


def check_user_creation(user):
    calls = []
    with replace(user, user_exists=lambda name: False,
                 run=lambda cmd, **kw: calls.append((cmd, kw))):
        user.create_user("checkupstudent", "samplepass12")
    require(calls[0][0][:3] == ["useradd", "-m", "-s"], "useradd not requested")
    require(calls[1][0] == ["chpasswd"] and
            calls[1][1]["input_text"] == "checkupstudent:samplepass12\n",
            "new password was not handed to chpasswd")


def check_ubuntu_password_change(user):
    hashes = iter(["old-hash", "new-hash"])
    inputs = iter(["new-pass-12", "new-pass-12"])
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return types.SimpleNamespace(returncode=0)

    with replace(user,
                 ubuntu_password_hash=lambda: next(hashes),
                 getpass=types.SimpleNamespace(getpass=lambda prompt: next(inputs)),
                 subprocess=types.SimpleNamespace(run=fake_run)):
        value = user.change_ubuntu_password("before setup")
    require(value == "new-pass-12", "confirmed password was not returned")
    require(calls == [(["chpasswd"], {
        "input": "ubuntu:new-pass-12\n", "text": True,
        "capture_output": True, "check": False})],
        "ubuntu password was not changed through chpasswd")

    prompts = iter(["password", "password"] * 3)
    with replace(user,
                 ubuntu_password_hash=lambda: "old-hash",
                 getpass=types.SimpleNamespace(getpass=lambda prompt: next(prompts)),
                 subprocess=types.SimpleNamespace(run=lambda *a, **k:
                                                   (_ for _ in ()).throw(AssertionError(
                                                       "default password reached chpasswd")))):
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                user.change_ubuntu_password("before setup")
        except SystemExit:
            pass
        else:
            raise AssertionError("default password was accepted")
    require("default ubuntu password" in output.getvalue(),
            "default-password rejection did not explain the actual reason")

    repeated = iter(["first-new-pass", "first-new-pass"])
    with replace(user,
                 ubuntu_password_hash=lambda: "old-hash",
                 getpass=types.SimpleNamespace(getpass=lambda prompt: next(repeated)),
                 subprocess=types.SimpleNamespace(run=lambda *a, **k:
                                                   (_ for _ in ()).throw(AssertionError(
                                                       "confirmation called chpasswd")))):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            value = user.change_ubuntu_password("after setup", "first-new-pass")
    require(value == "first-new-pass" and "keeping it" in output.getvalue(),
            "reusing the first password was rejected")


def check_ubuntu_hash_lookup(user):
    result = types.SimpleNamespace(returncode=0,
                                   stdout="ubuntu:$y$checkup-hash:20000:0:99999:7:::\n")
    with replace(user, subprocess=types.SimpleNamespace(run=lambda *a, **kw: result)):
        require(user.ubuntu_password_hash() == "$y$checkup-hash",
                "ubuntu shadow hash was not parsed")
    result.returncode = 2
    with replace(user, subprocess=types.SimpleNamespace(run=lambda *a, **kw: result)):
        try:
            user.ubuntu_password_hash()
        except SystemExit:
            pass
        else:
            raise AssertionError("missing ubuntu account was accepted")


def check_ubuntu_password_sequence(user):
    stages = []

    def fake_change(stage, current_password=None):
        stages.append((stage, current_password))
        return "first-new-password"

    with replace(user, must_be_root=lambda: None,
                 box_check=types.SimpleNamespace(choose_box=lambda: 2, run_checks=lambda *args: True),
                 change_ubuntu_password=fake_change,
                 setup_box=lambda: stages.append(("setup", None)) or ("test", "test", [], [])):
        user.main()
    require(stages == [("before box setup", None), ("setup", None),
                       ("again at the end of box setup", "first-new-password")],
            f"password changes were not required around setup: {stages}")

    stages.clear()

    def broken_setup():
        stages.append(("setup", None))
        raise RuntimeError("simulated setup failure")

    with replace(user, must_be_root=lambda: None,
                 box_check=types.SimpleNamespace(choose_box=lambda: 2, run_checks=lambda *args: True),
                 change_ubuntu_password=fake_change, setup_box=broken_setup):
        try:
            user.main()
        except RuntimeError:
            pass
        else:
            raise AssertionError("setup failure was hidden")
    require(stages[-1] == ("again at the end of box setup", "first-new-password"),
            "end password change was skipped after setup failure")


def check_account_boundaries(user):
    calls = []
    fake_subprocess = types.SimpleNamespace(
        run=lambda cmd, **kw: calls.append((cmd, kw)) or
        types.SimpleNamespace(returncode=0))
    with replace(user, subprocess=fake_subprocess):
        with contextlib.redirect_stdout(io.StringIO()):
            user.run(["true"], input_text="sample\n")
    require(calls == [(["true"], {"check": True, "text": True,
                                    "input": "sample\n"})],
            "command wrapper did not pass input to subprocess")

    with mock.patch.object(user.os, "geteuid", return_value=1000):
        try:
            user.must_be_root()
        except SystemExit:
            pass
        else:
            raise AssertionError("account setup did not require root")
    with mock.patch.object(user.os, "geteuid", return_value=0):
        user.must_be_root()

    with replace(user, pwd=types.SimpleNamespace(
            getpwnam=lambda name: (_ for _ in ()).throw(KeyError(name)))):
        require(user.user_exists("checkupstudent") is False,
                "missing user was reported as existing")


def check_account_log_and_setup(user):
    with tempfile.TemporaryDirectory(prefix="catchme-checkup-") as folder:
        log = pathlib.Path(folder) / "users.txt"
        user.append_users_log(log, "first")
        user.append_users_log(log, "second")
        require(log.read_text() == "first\nsecond\n", "users log did not append")

    calls = []
    settings = dict(user.CFG)
    settings.update(ssh=True, ftp=False, telnet=False, users_log="ignored.txt")
    with replace(user, CFG=settings,
                 gen_username=lambda: "checkupstudent",
                 gen_password=lambda: "samplepass12",
                 create_user=lambda *a: calls.append("create"),
                 grant_full_sudo=lambda *a, **kw: calls.append("sudo"),
                 write_desktop_file=lambda *a, **k: "/temporary/flag.txt",
                 setup_ssh=lambda *a: calls.append("ssh"),
                 append_users_log=lambda *a: calls.append("log")):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            user.setup_box()
    require(calls[:2] == ["create", "sudo"] and
            "ssh" in calls and "log" in calls,
            f"account setup called steps in an unexpected order: {calls}")
    require("Password: samplepass12" in output.getvalue(),
            "generated account password was not printed in the terminal")


def check_user_files(user):
    with tempfile.TemporaryDirectory(prefix="catchme-checkup-") as folder:
        root = pathlib.Path(folder)
        calls = []
        original_path = pathlib.Path
        (root / "etc/sudoers.d").mkdir(parents=True)

        def mapped_path(value):
            text = str(value)
            if text.startswith("/home/") or text.startswith("/etc/sudoers.d/"):
                return root / text.lstrip("/")
            return original_path(value)

        with replace(user, Path=mapped_path,
                     run=lambda cmd, **kw: calls.append(cmd),
                     subprocess=types.SimpleNamespace(run=lambda *a, **k:
                                                       types.SimpleNamespace(returncode=0))):
            user.write_desktop_file("checkupstudent", "flag.txt", "flag\n")
            user.grant_full_sudo("checkupstudent")
        require((root / "home/checkupstudent/Desktop/flag.txt").read_text() == "flag\n",
                "desktop flag not written")
        sudoers = root / "etc/sudoers.d/90-checkupstudent-fullsudo"
        require("NOPASSWD:ALL" in sudoers.read_text(), "sudo rule not written")
        require(any(cmd[0] == "chown" for cmd in calls), "desktop ownership not requested")


def check_service_setup(user):
    with tempfile.TemporaryDirectory(prefix="catchme-checkup-") as folder:
        root = pathlib.Path(folder)
        (root / "etc/ssh").mkdir(parents=True)
        (root / "etc").mkdir(exist_ok=True)
        (root / "etc/ssh/sshd_config").write_text("#Port 22\nPasswordAuthentication no\n")
        (root / "etc/vsftpd.conf").write_text("listen=NO\nanonymous_enable=NO\n")
        (root / "etc/inetd.conf").write_text("# original\n")
        (root / "etc/services").write_text("telnet\t23/tcp\n")
        original_path = pathlib.Path
        calls = []

        def mapped_path(value):
            text = str(value)
            return root / text.lstrip("/") if text.startswith("/etc/") else original_path(value)

        with replace(user, Path=mapped_path,
                     run=lambda cmd, **kw: calls.append(cmd),
                     subprocess=types.SimpleNamespace(run=lambda *a, **k:
                                                       types.SimpleNamespace(returncode=0))):
            user.setup_ssh("22")
            user.setup_ftp("21", True)
            user.setup_telnet("23")
        ssh = (root / "etc/ssh/sshd_config").read_text()
        ftp = (root / "etc/vsftpd.conf").read_text()
        telnet = (root / "etc/inetd.conf").read_text()
        require("Port 22\n" in ssh, "SSH port not set")
        require(any(cmd[:2] == ["sed", "-i"] for cmd in calls),
                "SSH password authentication edit not requested")
        require("anonymous_enable=YES" in ftp and "listen_port=21" in ftp,
                "FTP configuration not set")
        require("in.telnetd" in telnet, "Telnet service line not set")
    return "configuration written to temporary files; services not started"


def check_broadcast_format(broadcaster):
    lines = broadcaster.chunk_message_to_prebanner_lines("NEXT BOX: 10.1.2.3\nUSER: demo\n")
    require(all(line.startswith("#") and not line.startswith("SSH-") for line in lines),
            "clue lines are not marked as cleartext pre-identification lines")
    require(all(len(line) <= broadcaster.PREBANNER_LINE_MAX + 2 for line in lines),
            "clue line exceeds intended size")
    require("NEXT BOX: 10.1.2.3" in "\n".join(lines), "clue text lost")


def check_broadcast_transport(broadcaster):
    captured = bytearray()

    class FakeSocket:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def settimeout(self, seconds):
            pass

        def recv(self, size):
            return b"SSH-2.0-CheckupServer\r\n"

        def sendall(self, data):
            captured.extend(data)

    with replace(broadcaster,
                 PREBANNER_LINES=broadcaster.chunk_message_to_prebanner_lines(
                     "NEXT BOX: 10.1.2.3\nUSER: demo\nPASS: samplepass12")):
        with mock.patch.object(broadcaster.socket, "create_connection",
                               return_value=FakeSocket()):
            sent = broadcaster.send_prebanner_message("127.0.0.1")
    require(sent, "broadcaster reported send failure")
    require(b"NEXT BOX: 10.1.2.3" in captured and
            broadcaster.CLIENT_ID.encode() in captured, "clue or SSH ID missing on socket")
    return "socket interaction simulated; SSH server acceptance remains untested"


def check_broadcast_discovery(broadcaster):
    fake_arp = types.SimpleNamespace(stdout="? (10.15.2.2) at aa\n? (10.15.2.1) at bb")
    fake_route = types.SimpleNamespace(stdout="default via 10.15.2.1 dev ens5\n")
    fake_ip = types.SimpleNamespace(stdout="2: ens5 inet 10.15.2.9/24 brd 10.15.2.255")

    def fake_run(cmd, **kwargs):
        if cmd[:2] == ["arp", "-a"]:
            return fake_arp
        if cmd[:5] == ["ip", "-o", "route", "show", "default"]:
            return fake_route
        if cmd[:7] == ["ip", "-o", "-f", "inet", "addr", "show", "ens5"]:
            return fake_ip
        raise AssertionError(f"unexpected discovery command: {cmd}")

    with replace(broadcaster, subprocess=types.SimpleNamespace(run=fake_run)):
        require(broadcaster.detect_real_subnet() == "10.15.2.1/24",
                "subnet detection returned unexpected result")


def check_broadcast_selection(broadcaster):
    with tempfile.TemporaryDirectory(prefix="catchme-checkup-") as folder:
        output = str(pathlib.Path(folder) / "ssh_hosts.txt")
        with replace(broadcaster, SSH_HOSTS_FILE=output,
                     is_real_ssh_host=lambda ip: ip.endswith(".2")):
            selected = broadcaster.validate_ssh_hosts(["10.0.0.1", "10.0.0.2"])
        require(selected == ["10.0.0.2"], f"wrong SSH target selection: {selected}")
        require(pathlib.Path(output).read_text().strip() == "10.0.0.2",
                "selected SSH hosts not recorded")


def check_broadcast_host_scan(broadcaster):
    with tempfile.TemporaryDirectory(prefix="catchme-checkup-") as folder:
        hosts_file = pathlib.Path(folder) / "hosts.txt"

        def fake_run(cmd, **kw):
            require("nmap -n -sn" in cmd, "Nmap sweep was not requested")
            hosts_file.write_text("10.0.0.1\n10.0.0.2\n")

        with replace(broadcaster, LIVE_HOSTS_FILE=str(hosts_file),
                     subprocess=types.SimpleNamespace(run=fake_run)):
            hosts = broadcaster.discover_live_hosts("10.0.0.0/24")
        require(hosts == ["10.0.0.1", "10.0.0.2"],
                f"Nmap results were not parsed: {hosts}")


def check_broadcast_host_probe(broadcaster):
    class FakeSocket:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def settimeout(self, seconds):
            pass

        def recv(self, size):
            return b"SSH-2.0-CheckupServer\r\n"

    with mock.patch.object(broadcaster.socket, "create_connection",
                           return_value=FakeSocket()):
        require(broadcaster.is_real_ssh_host("10.0.0.2"),
                "SSH banner was rejected")
    with mock.patch.object(broadcaster.socket, "create_connection",
                           side_effect=ConnectionRefusedError):
        require(not broadcaster.is_real_ssh_host("10.0.0.3"),
                "closed port was accepted as SSH")


def check_broadcast_wave(broadcaster):
    sent = []
    with replace(broadcaster, BURST_COUNT=2,
                 send_prebanner_message=lambda ip: sent.append(ip) or True):
        with contextlib.redirect_stdout(io.StringIO()):
            broadcaster.broadcast_wave(["10.0.0.1", "10.0.0.2"], 1)
    require(sorted(sent) == ["10.0.0.1", "10.0.0.1",
                             "10.0.0.2", "10.0.0.2"],
            f"broadcast burst count changed: {sent}")


def check_broadcast_main(broadcaster):
    calls = []

    class EndLoop(Exception):
        pass

    fake_time = types.SimpleNamespace(time=lambda: 0,
                                      sleep=lambda seconds: (_ for _ in ()).throw(EndLoop()))
    with replace(broadcaster,
                 detect_real_subnet=lambda: "10.0.0.0/24",
                 discover_live_hosts=lambda subnet: ["10.0.0.2"],
                 validate_ssh_hosts=lambda hosts: hosts,
                 broadcast_wave=lambda hosts, wave: calls.append((hosts, wave)),
                 time=fake_time):
        try:
            broadcaster.main()
        except EndLoop:
            pass
    require(calls == [(["10.0.0.2"], 1)],
            f"broadcast main loop did not send its first wave: {calls}")


def check_exit_handlers():
    for name in ("tcp_broadcast.py", "tcp_interval.py", "icmp_interval.py"):
        module = safe_load(name)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                module.handle_exit(None, None)
        except SystemExit as exc:
            require(exc.code == 0, f"{name} exit handler returned error {exc.code}")
        else:
            raise AssertionError(f"{name} did not stop on SIGINT")


def check_suggestion_helpers(suggestion):
    require(suggestion.safe_filename("  Ada / Lovelace  ") == "Ada__Lovelace",
            "suggestion filename sanitization changed")
    existing = {"/home", "/home/kali"}
    created = []

    class FakeSFTP:
        def stat(self, path):
            if path not in existing:
                raise FileNotFoundError(path)

        def mkdir(self, path):
            existing.add(path)
            created.append(path)

    suggestion.sftp_mkdir_p(FakeSFTP(), "/home/kali/Desktop/Suggestions")
    require(created == ["/home/kali/Desktop", "/home/kali/Desktop/Suggestions"],
            f"SFTP directory creation changed: {created}")

    class FakeSocket:
        def connect(self, address):
            require(address == ("10.0.0.1", 1), "local IP probe changed")

        def getsockname(self):
            return ("10.0.0.9", 40000)

        def close(self):
            pass

    with mock.patch.object(suggestion.socket, "socket", return_value=FakeSocket()):
        require(suggestion.get_local_ip("10.0.0.1") == "10.0.0.9",
                "source IP was not read from socket")


def check_suggestion_submission(suggestion):
    uploaded = []

    class FakeSFTP:
        def stat(self, path):
            return None

        def put(self, local, remote):
            uploaded.append((pathlib.Path(local).read_text(), remote))

        def close(self):
            pass

    class FakeSSH:
        def set_missing_host_key_policy(self, policy):
            pass

        def connect(self, **kwargs):
            require(kwargs["hostname"] == suggestion.DEST_HOST, "wrong SFTP destination")

        def open_sftp(self):
            return FakeSFTP()

        def close(self):
            pass

    fake_paramiko = types.SimpleNamespace(SSHClient=FakeSSH, AutoAddPolicy=lambda: object())
    with replace(suggestion, paramiko=fake_paramiko, get_local_ip=lambda host: "10.0.0.9"):
        with mock.patch("builtins.input", side_effect=["Ada", "A suggestion"]):
            with contextlib.redirect_stdout(io.StringIO()):
                suggestion.main()
    require(len(uploaded) == 1 and "Ada:10.0.0.9:" in uploaded[0][0]
            and "A suggestion" in uploaded[0][0], "suggestion text was not uploaded")
    return "SFTP call path simulated; real Box 5 login remains untested"


def check_suggestion_configuration(suggestion):
    defaults = ("10.1.1.50", "kali", "kalikalikali", "/home/kali/Desktop/Suggestions")
    actual = (suggestion.DEST_HOST, suggestion.DEST_USER,
              suggestion.DEST_PASS, suggestion.DEST_DIR)
    require(actual != defaults, "Box 5 destination still has sample IP/account/password")


def check_wireshark_popup(monitor):
    shown = []

    class FakeRoot:
        def withdraw(self):
            pass

        def destroy(self):
            pass

    with replace(monitor, tk=types.SimpleNamespace(Tk=FakeRoot),
                 messagebox=types.SimpleNamespace(
                     showinfo=lambda title, body: shown.append((title, body)))):
        monitor.show_popup_message()
    require(len(shown) == 1, "Wireshark popup was not shown")
    require("signature" in shown[0][1].lower(),
            "popup does not ask for the student's signature as the notes specify")


def check_wireshark_detector(monitor):
    shown = []

    class FakeProcess:
        def name(self):
            return "wireshark"

    def stop_after_one_poll(seconds):
        raise StopIteration("one poll complete")

    with replace(monitor,
                 psutil=types.SimpleNamespace(process_iter=lambda **kw: [FakeProcess()]),
                 show_popup_message=lambda: shown.append(True),
                 time=types.SimpleNamespace(sleep=stop_after_one_poll)):
        try:
            monitor.monitor_wireshark()
        except StopIteration:
            pass
    require(shown == [True], "running Wireshark was not detected")


def main(show_results=True):
    mode = "static, read-only" if show_results else "static + live network checks"
    print(f"Catch Me annual checkup ({mode})")
    print(f"Materials: {HERE}\n")

    for path in sorted(HERE.glob("*.py")):
        check(f"Syntax: {path.name}", lambda name=path.name: check_syntax(name))

    check("Download archive matches all source files", check_archive)
    check("Instructions name files that exist", check_named_files)
    check("Remote capture includes entry clue", check_capture_filter)
    check("Walkthrough does not reveal old Ubuntu login", check_default_login_example)
    check("ICMP missing-dependency handler has imports", check_missing_fallback_import)
    check("Entry clue is configured", check_entry_clue)

    for filename in ("basic_tcp.py", "tcp_single.py", "tcp_interval.py",
                     "basic_udp.py", "udp_single.py", "basic_icmp.py",
                     "icmp_single.py", "icmp_interval.py"):
        check(f"Configured sender: {filename}",
              lambda name=filename: check_sender_settings(name))

    try:
        user = safe_load("new_rand_user.py")
    except BaseException as exc:
        RESULTS.append(("FAIL", "Load account helper", f"{type(exc).__name__}: {exc}"))
    else:
        check("Account, password, and flag helpers", lambda: check_user_helpers(user))
        check("Account command and root boundaries", lambda: check_account_boundaries(user))
        check("Ubuntu password hash lookup", lambda: check_ubuntu_hash_lookup(user))
        check("Ubuntu password change and default rejection", lambda: check_ubuntu_password_change(user))
        check("Ubuntu password changes before and after setup", lambda: check_ubuntu_password_sequence(user))
        check("Create user passes password to chpasswd", lambda: check_user_creation(user))
        check("Desktop flag and sudo rule", lambda: check_user_files(user))
        check("SSH, FTP, and Telnet configuration", lambda: check_service_setup(user))
        check("Account log and setup sequence", lambda: check_account_log_and_setup(user))

    try:
        broadcaster = safe_load("tcp_broadcast.py")
    except BaseException as exc:
        RESULTS.append(("FAIL", "Load TCP broadcaster", f"{type(exc).__name__}: {exc}"))
    else:
        check("Broadcast clue formatting", lambda: check_broadcast_format(broadcaster))
        check("Broadcast clue bytes on local socket", lambda: check_broadcast_transport(broadcaster))
        check("Broadcast subnet detection", lambda: check_broadcast_discovery(broadcaster))
        check("Broadcast host sweep", lambda: check_broadcast_host_scan(broadcaster))
        check("Broadcast SSH host probe", lambda: check_broadcast_host_probe(broadcaster))
        check("Broadcast SSH target selection", lambda: check_broadcast_selection(broadcaster))
        check("Broadcast wave count", lambda: check_broadcast_wave(broadcaster))
        check("Broadcast main loop", lambda: check_broadcast_main(broadcaster))

    try:
        suggestion = safe_load("ppsCTFsuggestion_easy.py")
    except BaseException as exc:
        RESULTS.append(("FAIL", "Load suggestion box", f"{type(exc).__name__}: {exc}"))
    else:
        check("Suggestion filename and SFTP paths", lambda: check_suggestion_helpers(suggestion))
        check("Suggestion submission call path", lambda: check_suggestion_submission(suggestion))
        check("Suggestion Box 5 destination", lambda: check_suggestion_configuration(suggestion))

    try:
        monitor = safe_load("wiresharkspy.py")
    except BaseException as exc:
        RESULTS.append(("FAIL", "Load Wireshark monitor", f"{type(exc).__name__}: {exc}"))
    else:
        check("Wireshark process detector", lambda: check_wireshark_detector(monitor))
        check("Wireshark signature popup", lambda: check_wireshark_popup(monitor))

    check("Sender exit handlers", check_exit_handlers)
    check("Live receiver packet matching", check_live_receiver_packet_matching)

    review("CYBER.ORG reachability and packet capture",
           "Test the actual five VM IPs and student capture path in the current range.")
    review("CYBER.ORG VM idle timer",
           "A running sender or responding service does not prove the VM stays active.")
    review("Real SSH/FTP/Telnet and SFTP login",
           "Temporary configuration and mocked SFTP cannot verify live services or credentials.")

    if not show_results:
        return
    return report_results()


def report_results():
    for status, label, detail in RESULTS:
        print(f"[{status}] {label}" + (f" — {detail}" if detail else ""))
    counts = {status: sum(item[0] == status for item in RESULTS)
              for status in ("PASS", "FAIL", "REVIEW")}
    print(f"\nSummary: {counts['PASS']} pass, {counts['FAIL']} fail, "
          f"{counts['REVIEW']} require live review")
    return 1 if counts["FAIL"] else 0


def live_ubuntu_default_check():
    result = subprocess.run(["getent", "shadow", "ubuntu"],
                            capture_output=True, text=True, check=False)
    require(result.returncode == 0 and result.stdout.startswith("ubuntu:"),
            "cannot read ubuntu account from local shadow database")
    password_hash = result.stdout.split(":", 2)[1]
    if password_hash.startswith(("!", "*")):
        return "ubuntu account is locked"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        try:
            import crypt
        except ImportError:
            raise ReviewNeeded("Python crypt is absent; cannot check the old password") from None
        candidate = crypt.crypt("password", password_hash)
    if not candidate or candidate.startswith("*0"):
        raise ReviewNeeded("system crypt cannot verify this password hash format")
    require(candidate != password_hash, "ubuntu still accepts the default password")
    return "the default password does not match the local ubuntu hash"


def live_local_ip_check(expected_ip):
    result = subprocess.run(["ip", "-o", "-4", "addr", "show"],
                            capture_output=True, text=True, check=False)
    require(result.returncode == 0, "could not list this VM's IPv4 addresses")
    assigned = re.findall(r"\binet\s+(\d+\.\d+\.\d+\.\d+)/", result.stdout)
    require(expected_ip in assigned,
            f"this VM has {assigned}, but its --box entry is {expected_ip}")


def latest_user_fields(users_log):
    path = pathlib.Path(users_log)
    if not path.is_absolute() and not path.is_file():
        path = HERE / path
    require(path.is_file(), f"users log not found: {path}; use --users-log")
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    require(lines, "users log is empty")
    return dict(part.split("=", 1) for part in lines[-1].split("\t") if "=" in part)


def live_account_and_flag_check(users_log):
    fields = latest_user_fields(users_log)
    username = fields.get("user", "")
    flag = fields.get("flag", "")
    flag_path = pathlib.Path(fields.get("flag_path", ""))
    require(username and flag and flag_path.is_file(),
            "latest user or desktop flag is missing")
    import pwd
    pwd.getpwnam(username)
    require(flag in flag_path.read_text(encoding="utf-8"),
            "latest desktop flag does not match the users log")
    sudoers = pathlib.Path(f"/etc/sudoers.d/90-{username}-fullsudo")
    require(sudoers.is_file() and "NOPASSWD:ALL" in sudoers.read_text(),
            "generated next-hop account lacks its expected sudo rule")
    return f"latest generated account {username} and flag exist"


def live_service_check(port, expected_banner=None):
    with socket.create_connection(("127.0.0.1", port), timeout=3) as connection:
        connection.settimeout(3)
        if expected_banner:
            banner = connection.recv(256)
            require(banner.startswith(expected_banner),
                    f"port {port} answered without the expected {expected_banner!r} banner")
    return f"local port {port} accepted a connection"


def live_sftp_check(box5_ip):
    suggestion = safe_load("ppsCTFsuggestion_easy.py")
    require(suggestion.DEST_HOST == box5_ip,
            "suggestion box DEST_HOST does not match Box 5")
    require(suggestion.DEST_PASS != "kalikalikali",
            "suggestion box still contains the sample password")
    try:
        import paramiko
    except ImportError:
        raise AssertionError("Paramiko is not installed on Box 4") from None
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(hostname=suggestion.DEST_HOST, port=22,
                       username=suggestion.DEST_USER,
                       password=suggestion.DEST_PASS, timeout=5,
                       banner_timeout=5, auth_timeout=5,
                       allow_agent=False, look_for_keys=False)
        with client.open_sftp() as sftp:
            suggestion.sftp_mkdir_p(sftp, suggestion.DEST_DIR)
            test_path = (suggestion.DEST_DIR.rstrip("/")
                         + f"/.catchme_annual_checkup_{os.getpid()}_{int(time.time())}.txt")
            try:
                with sftp.open(test_path, "wb") as output:
                    output.write(b"Catch Me annual checkup\n")
                with sftp.open(test_path, "rb") as uploaded:
                    require(uploaded.read() == b"Catch Me annual checkup\n",
                            "SFTP file did not read back correctly")
            finally:
                try:
                    sftp.remove(test_path)
                except FileNotFoundError:
                    pass
    finally:
        client.close()
    return "Box 4 uploaded, read, and removed a test file on Box 5"


class LiveReceiver:
    """Receive one tagged packet without hiding setup or capture errors."""

    def __init__(self, label, kind, expected_ip, marker):
        self.label = label
        self.kind = kind
        self.expected_ip = expected_ip
        self.marker = marker.encode("ascii")
        self.found = threading.Event()
        self.stop = threading.Event()
        self.error = None
        self.sock = None
        self.thread = None

    def start(self):
        if self.kind == "icmp":
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP)
        elif self.kind == "ssh_wire":
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
        elif self.kind == "tcp":
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.sock.bind(("0.0.0.0", 9001))
            self.sock.listen(5)
        elif self.kind == "udp":
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock.bind(("0.0.0.0", 9002))
        self.sock.settimeout(0.5)
        self.thread = threading.Thread(target=self._listen, daemon=True)
        self.thread.start()

    def _listen(self):
        try:
            while not self.stop.is_set() and not self.found.is_set():
                try:
                    if self.kind == "tcp":
                        connection, address = self.sock.accept()
                        with connection:
                            connection.settimeout(1)
                            packet = connection.recv(4096)
                        source_ip = address[0]
                    else:
                        packet, address = self.sock.recvfrom(65535)
                        source_ip = address[0]
                except socket.timeout:
                    continue
                if source_ip != self.expected_ip or self.marker not in packet:
                    continue
                if self.kind == "icmp":
                    header = (packet[0] & 15) * 4
                    if len(packet) <= header or packet[header] != 8:
                        continue
                if self.kind == "ssh_wire":
                    header = (packet[0] & 15) * 4
                    if len(packet) < header + 4 or struct.unpack(
                            "!H", packet[header + 2:header + 4])[0] != 22:
                        continue
                self.found.set()
        except BaseException as exc:
            self.error = exc

    def finish(self):
        self.stop.set()
        if self.thread:
            self.thread.join(timeout=2)
        if self.sock:
            self.sock.close()
        if self.error:
            RESULTS.append(("FAIL", self.label,
                            f"capture error: {type(self.error).__name__}: {self.error}"))
        elif self.found.is_set():
            RESULTS.append(("PASS", self.label, "tagged probe arrived from the expected VM"))
        else:
            RESULTS.append(("FAIL", self.label,
                            "no tagged probe arrived during the live window"))


def check_live_receiver_packet_matching():
    marker = "CMLIVE:checkup"
    source_ip = "10.0.0.2"
    ip_header = bytearray(20)
    ip_header[0] = 0x45
    ip_header[12:16] = socket.inet_aton(source_ip)
    icmp_packet = bytes(ip_header) + bytes([8, 0, 0, 0]) + marker.encode()
    tcp_header = struct.pack("!HH", 50000, 22) + bytes(16)
    ssh_packet = bytes(ip_header) + tcp_header + marker.encode()

    class FakeRawSocket:
        def __init__(self, packet):
            self.packet = packet

        def recvfrom(self, size):
            return self.packet, (source_ip, 0)

    for kind, packet in (("icmp", icmp_packet), ("ssh_wire", ssh_packet),
                         ("udp", marker.encode())):
        receiver = LiveReceiver("test", kind, source_ip, marker)
        receiver.sock = FakeRawSocket(packet)
        receiver._listen()
        require(receiver.found.is_set() and receiver.error is None,
                f"{kind} tagged packet was not recognized")

    class FakeTCPConnection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def settimeout(self, seconds):
            pass

        def recv(self, size):
            return marker.encode()

    class FakeTCPSocket:
        def accept(self):
            return FakeTCPConnection(), (source_ip, 50000)

    receiver = LiveReceiver("test", "tcp", source_ip, marker)
    receiver.sock = FakeTCPSocket()
    receiver._listen()
    require(receiver.found.is_set() and receiver.error is None,
            "TCP tagged packet was not recognized")


def live_send(box, ips, marker):
    if box == 1:
        broadcaster = safe_load("tcp_broadcast.py")
        broadcaster.PREBANNER_LINES = broadcaster.chunk_message_to_prebanner_lines(marker)
        require(broadcaster.send_prebanner_message(ips[1]),
                "Box 1 TCP/22 broadcaster could not send to Box 2")
    elif box == 2:
        try:
            from scapy.all import ICMP, IP, Raw, send
        except ImportError:
            raise AssertionError("Scapy is required by the Box 2 ICMP sender") from None
        send(IP(dst=ips[0]) / ICMP() / Raw(load=marker), verbose=0)
    elif box == 3:
        with socket.create_connection((ips[1], 9001), timeout=3) as connection:
            connection.sendall(marker.encode("ascii"))
    elif box == 4:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as connection:
            connection.sendto(marker.encode("ascii"), (ips[2], 9002))


def live_main(args):
    main(show_results=False)
    try:
        if args.box is None:
            args.box = int(input("This VM's box number (1-5): ").strip())
        if not args.ips:
            args.ips = input("Five VM IPs in Box 1-5 order, separated by commas: ").strip()
        require(args.box in range(1, 6), "box number must be 1 through 5")
        ips = [str(ipaddress.ip_address(item.strip())) for item in args.ips.split(",")]
        require(len(ips) == 5 and len(set(ips)) == 5,
                "--ips needs five different IPv4 addresses in box order")
        require(all("." in ip for ip in ips), "--ips requires IPv4 addresses")
        require(10 <= args.duration <= 900, "--duration must be 10 to 900 seconds")
        require(os.geteuid() == 0, "run live mode with sudo on each Ubuntu VM")
    except BaseException as exc:
        RESULTS.append(("FAIL", "Live arguments", f"{type(exc).__name__}: {exc}"))
        return report_results()

    box = args.box
    try:
        live_local_ip_check(ips[box - 1])
    except BaseException as exc:
        RESULTS.append(("FAIL", "LIVE this VM matches --box",
                        f"{type(exc).__name__}: {exc}; no network probes sent"))
        return report_results()
    RESULTS.append(("PASS", "LIVE this VM matches --box", ips[box - 1]))
    check("LIVE ubuntu default password is gone", live_ubuntu_default_check)
    check("LIVE generated account and desktop flag",
          lambda: live_account_and_flag_check(args.users_log))
    try:
        service_text = latest_user_fields(args.users_log)["services"]
        require(service_text != "none", "no services were logged by box setup")
        services = [entry.split(":", 1) for entry in service_text.split(",")]
    except BaseException as exc:
        RESULTS.append(("FAIL", "LIVE configured services",
                        f"{type(exc).__name__}: {exc}"))
    else:
        for service, port_text in services:
            try:
                port = int(port_text)
                require(1 <= port <= 65535, "port is outside 1-65535")
            except (ValueError, AssertionError) as exc:
                RESULTS.append(("FAIL", f"LIVE local {service} service",
                                f"invalid logged port: {exc}"))
                continue
            banner = {"ssh": b"SSH-", "ftp": b"220"}.get(service)
            check(f"LIVE local {service} service",
                  lambda p=port, b=banner: live_service_check(p, b))

    tag = hashlib.sha256(",".join(ips).encode()).hexdigest()[:12]
    receiver_specs = {
        1: [("LIVE Box 2 -> Box 1 ICMP payload", "icmp", ips[1], f"CMICMP:{tag}:2-1")],
        2: [("LIVE Box 1 -> Box 2 TCP/22 payload", "ssh_wire", ips[0], f"CMSSH:{tag}:1-2"),
            ("LIVE Box 3 -> Box 2 TCP/9001 payload", "tcp", ips[2], f"CMTCP:{tag}:3-2")],
        3: [("LIVE Box 4 -> Box 3 UDP/9002 payload", "udp", ips[3], f"CMUDP:{tag}:4-3")],
    }
    receivers = []
    for spec in receiver_specs.get(box, []):
        receiver = LiveReceiver(*spec)
        try:
            receiver.start()
        except BaseException as exc:
            RESULTS.append(("FAIL", spec[0],
                            f"could not start receiver: {type(exc).__name__}: {exc}"))
            if receiver.sock:
                receiver.sock.close()
        else:
            receivers.append(receiver)

    markers = {1: f"CMSSH:{tag}:1-2", 2: f"CMICMP:{tag}:2-1",
               3: f"CMTCP:{tag}:3-2", 4: f"CMUDP:{tag}:4-3"}
    sent = False
    send_error = None
    print(f"\nLIVE Box {box}: exchanging tagged probes for {args.duration} seconds. "
          "Start the checkup on all five VMs now.\n")
    deadline = time.monotonic() + args.duration
    try:
        while time.monotonic() < deadline:
            if box in markers:
                try:
                    live_send(box, ips, markers[box])
                    sent = True
                except BaseException as exc:
                    send_error = f"{type(exc).__name__}: {exc}"
            time.sleep(2)
    except KeyboardInterrupt:
        RESULTS.append(("FAIL", "LIVE run completed", "interrupted before the window ended"))
    finally:
        for receiver in receivers:
            receiver.finish()

    if box in markers:
        RESULTS.append(("PASS" if sent else "FAIL", f"LIVE Box {box} outbound probe",
                        "at least one send succeeded" if sent else (send_error or "no send succeeded")))
    if box == 4:
        check("LIVE Box 4 -> Box 5 SFTP login",
              lambda: live_sftp_check(ips[4]))
    return report_results()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true",
                        help="run tagged probes on the five actual Ubuntu VMs")
    parser.add_argument("--box", type=int, choices=range(1, 6),
                        help="this VM's box number (prompted if omitted)")
    parser.add_argument("--ips", help="five VM IPs in box order (prompted if omitted)")
    parser.add_argument("--duration", type=int, default=180,
                        help="seconds to exchange probes; default 180")
    parser.add_argument("--users-log", default="users.txt",
                        help="users.txt written by new_rand_user.py on this VM")
    args = parser.parse_args()
    raise SystemExit(live_main(args) if args.live else main())
