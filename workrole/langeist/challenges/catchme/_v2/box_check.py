"""Live Catch Me service checks, run by new_rand_user.py on each Ubuntu VM."""
import getpass
import ipaddress
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import time


def choose_box():
    while True:
        choice = input("Set up which box? [1/2/3/4/5] ").strip()
        if choice in ("1", "2", "3", "4", "5"):
            return int(choice)
        print("Enter a number from 1 to 5.")


def peer_ip(prompt):
    while True:
        try:
            return str(ipaddress.IPv4Address(input(prompt).strip()))
        except ipaddress.AddressValueError:
            print("Enter the VM's IPv4 address.")


def check_service(ip, service, port, entry=False):
    with socket.create_connection((ip, int(port)), timeout=4) as conn:
        conn.settimeout(4)
        prefix = {"ssh": b"SSH-", "ftp": b"220"}.get(service)
        if prefix and not conn.makefile("rb").readline(512).startswith(prefix):
            raise ValueError(f"unexpected {service} greeting")
        if entry:
            conn.sendall(b"SSH-2.0-CatchMeEntryTest\r\n")


PREFIX = b"CATCHME-CHECK-"


def reply(packet):
    if len(packet) == len(PREFIX) + 16 and packet.startswith(PREFIX):
        return b"OK " + packet
    return b""


def serve(role, bind_ip=""):
    tcp = role == 2
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM if tcp else socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((bind_ip, 9001 if tcp else 9002))
        if tcp:
            sock.listen()
        while True:
            if tcp:
                client, _ = sock.accept()
                with client:
                    client.settimeout(3)
                    try:
                        data = client.makefile("rb").read(128)
                        client.sendall(reply(data))
                    except OSError:
                        pass
            else:
                data, address = sock.recvfrom(128)
                answer = reply(data)
                if answer:
                    sock.sendto(answer, address)


def exchange(role, ip):
    token = PREFIX + secrets.token_hex(8).encode()
    if role == 2:
        with socket.create_connection((ip, 9001), timeout=3) as sock:
            sock.sendall(token)
            sock.shutdown(socket.SHUT_WR)
            answer = sock.makefile("rb").read(128)
    else:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(3)
            sock.connect((ip, 9002))
            sock.send(token)
            answer = sock.recv(128)
    if answer != reply(token):
        raise ValueError("receiver did not acknowledge this test packet")


def start_receiver(role):
    # Install a copy readable by DynamicUser even if the instructor's home is private.
    dest = Path("/run/catchme-v2")
    dest.mkdir(exist_ok=True, mode=0o755)
    worker = dest / "receiver.py"
    shutil.copyfile(__file__, worker)
    worker.chmod(0o644)
    unit = f"catchme-v2-box{role}-receiver"
    subprocess.run(["systemctl", "stop", unit], capture_output=True)
    subprocess.run(["systemd-run", "--quiet", "--collect", "--unit", unit,
                    "--property=DynamicUser=yes", "/usr/bin/python3", "-I",
                    str(worker), "receive", str(role)], check=True)
    for attempt in range(6):
        try:
            exchange(role, "127.0.0.1")
            return
        except OSError:
            if attempt == 5:
                raise
            time.sleep(0.25)


def box5_upload():
    import importlib
    try:
        import paramiko
    except ImportError:
        subprocess.run(["apt-get", "install", "-y", "python3-paramiko"], check=True)
        importlib.invalidate_caches()
        import paramiko
    while True:
        fields = getpass.getpass("Paste the Box 5 login line (hidden): ").split()
        if len(fields) == 3:
            host, user, password = fields
            try:
                host = str(ipaddress.IPv4Address(host))
                break
            except ValueError:
                pass
        print("Expected: IPv4 username password")
    with paramiko.SSHClient() as client:
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(host, username=user, password=password, timeout=5,
                       auth_timeout=5, banner_timeout=5, look_for_keys=False, allow_agent=False)
        with client.open_sftp() as sftp:
            sftp.get_channel().settimeout(5)
            directory = f"/home/{user}/Desktop/Suggestions"
            try:
                sftp.stat(directory)
            except FileNotFoundError:
                sftp.mkdir(directory)
            marker = secrets.token_hex(12).encode()
            path = f"{directory}/.check-{marker.decode()}"
            output = sftp.open(path, "wx")
            try:
                with output:
                    output.write(marker)
                with sftp.open(path, "rb") as saved:
                    if saved.read(128) != marker:
                        raise ValueError("uploaded data did not match")
            finally:
                sftp.remove(path)


def run_checks(box, services, username, password):
    failed = []
    def check(label, action, *args):
        try:
            action(*args)
            print(f"PASS  {label}")
        except Exception as exc:
            failed.append(label)
            print(f"FAIL  {label} ({exc})")

    for service, port in services:
        check(f"local {service} on port {port}", check_service, "127.0.0.1", service, port)
    if box in (2, 3):
        check("receiver for the next box", start_receiver, box)

    if box == 5:
        addresses = subprocess.check_output(["hostname", "-I"], text=True).split()
        addresses = [ip for ip in addresses if "." in ip and ":" not in ip]
        ip = addresses[0] if len(addresses) == 1 else peer_ip("This box's range IPv4: ")
        print(f"Box 5 login line for Box 4:\n{ip} {username} {password}")
    else:
        label = "Entry capture VM" if box == 1 else f"Box {box-1}"
        ip = peer_ip(f"{label} IPv4: ")
        if box == 1:
            check(f"SSH greeting and entry marker sent to {ip}:22", check_service, ip, "ssh", 22, True)
        elif box == 2:
            check(f"ICMP echo reply from {ip}", ping, ip)
        else:
            check(f"{'TCP/9001' if box == 3 else 'UDP/9002'} acknowledged by {ip}", exchange, box-1, ip)
        if box == 4:
            check("Box 4 to Box 5 SFTP write and read", box5_upload)
    print(f"Box {box}: " + (f"{len(failed)} failed" if failed else "checks passed"))
    return not failed


def ping(ip):
    subprocess.run(["ping", "-n", "-c", "1", "-W", "3", "-p", "43415443484d45", ip],
                   check=True, timeout=6)


if __name__ == "__main__" and sys.argv[1:] in (["receive", "2"], ["receive", "3"]):
    serve(int(sys.argv[2]))
