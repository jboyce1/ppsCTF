#!/usr/bin/env python3
"""Corner Pocket instructor setup. Run once per disposable Ubuntu range VM."""
import argparse
import hashlib
import ipaddress
import os
from pathlib import Path
import pwd
import secrets
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile, BadZipFile

BASE = "https://raw.githubusercontent.com/jboyce1/ppsCTF/main/challenges/CornerPocket/"
ARCHIVES = {
    1: ("cp1.zip", "e313c02a267d8cec13a66ab85181f26f4f8b571361c25af41df18c62483554b2"),
    2: ("cp2.zip", "2efa7807a95e704728d77b36065d86bc06c559b17bdd3e8974b86858bc4d52ff"),
    3: ("CornerPocket3.zip", "263703f040707751d6209cf5872b557a76b53443c7844ede0abe949cddae1f94"),
}
USER_CHOICES = [
    "stjones8",
    "stmiller4",
    "stbrown8",
]

PASSWORD_CHOICES = [
    "Y0uf0undm3B@!",
    "P@ssw0rd!",
    "Secur1ty!",
    "Cha1nL0ck!",
    "H@ckM3N0w!",
    "Saf3Guard!",
    "K33p0ut!",
    "Pr0t3ct!",
    "F0rtR3ss!",
    "Gu@rd1@n!",
    "LockD0wn!",
]

USERNAME = "rogerdodger"
USER_PASSWORD = "j@ney8aby"


def run(*args, **kwargs):
    return subprocess.run(args, check=True, text=True, **kwargs)


def download(box):
    name, digest = ARCHIVES[box]
    with urlopen(BASE + name, timeout=30) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        sys.exit(f"{name} differs from the tested archive. Check the published file.")
    return data


def configure_ssh(user):
    run("systemctl", "start", "ssh")
    config = Path("/etc/ssh/sshd_config")
    previous = config.read_bytes()
    rule = f"\nMatch User {user}\n    PasswordAuthentication yes\n".encode()
    try:
        with config.open("ab") as stream:
            stream.write(rule)
        run("sshd", "-t")
        settings = run("sshd", "-T", "-C", f"user={user}", capture_output=True)
        if "passwordauthentication yes" not in settings.stdout.splitlines():
            sys.exit(f"SSH password authentication is still disabled for {user}.")
        run("systemctl", "reload", "ssh")
    except BaseException:
        config.write_bytes(previous)
        raise


def choose(prompt, options):
    for number, label in enumerate(options, 1):
        print(f"  {number}. {label}")
    while True:
        answer = input(prompt).strip()
        if answer in map(str, range(1, len(options) + 1)):
            return int(answer)
        print(f"Enter a number from 1 to {len(options)}.")


def range_ip():
    addresses = run("hostname", "-I", capture_output=True).stdout.split()
    addresses = list(dict.fromkeys(addresses))
    if not addresses:
        sys.exit("No VM address found. Check the range network and try again.")
    if len(addresses) == 1:
        return addresses[0]
    print("This VM has several addresses. Choose its range IP.")
    return addresses[choose("Address number: ", addresses) - 1]


def shared_account(user):
    while True:
        name = user or input("Existing shared Box 1 username: ").strip()
        try:
            account = pwd.getpwnam(name)
        except KeyError:
            account = None
        if (not account or account.pw_uid == 0 or not name.isascii()
                or not name.replace("-", "").replace("_", "").isalnum()):
            message = "Enter an existing non-root account."
        elif run("passwd", "-S", name, capture_output=True).stdout.split()[1] != "P":
            message = "The shared account needs an existing unlocked password."
        else:
            return account
        if user:
            sys.exit(message)
        print(message)


def previous_ip(box):
    while True:
        try:
            return str(ipaddress.ip_address(input(f"Box {box - 1} IP address: ").strip()))
        except ValueError:
            print("Enter the IP address printed by the previous box.")


def summary(box, address, user, password, destination, target):
    print(f"\n=== Corner Pocket | Box {box} setup complete ===")
    print("Share with students" if box == 1 else "Instructor only")
    print(f"  IP address    {address}")
    print(f"  Username      {user}")
    print(f"  Password      {password or 'Use the existing shared password (unchanged)'}")
    print(f"  SSH           ssh {user}@{address}")
    print(f"  Files         {destination}")
    if box < 3:
        print(f"Next: On Box {box + 1}, select {box + 1} and enter {address} for Box {box}.")
    else:
        print("Next: Verify student access to Box 1. Share only the Box 1 login.")
    if target:
        print(f"Checking Box {box - 1} at {target}...", flush=True)
        result = subprocess.run(["ping", "-c", "1", "-W", "2", target],
                                stdout=subprocess.DEVNULL)
        if result.returncode == 0:
            print(f"Box {box - 1} replied.")
        else:
            print(f"No reply confirmed. Check the Box {box - 1} address and network.")
        print("Continuous ping running. Leave this terminal open. Ctrl+C stops ping.", flush=True)
        try:
            run("ping", "-q", target)
        except KeyboardInterrupt:
            print("Ping stopped. Setup is unchanged.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("box", nargs="?", type=int, choices=ARCHIVES)
    parser.add_argument("--user", help="Existing shared account on Box 1")
    args = parser.parse_args()
    box = args.box
    if os.geteuid() != 0:
        sys.exit("Run with sudo from the range VM console.")
    state = Path("/var/lib/cornerpocket")
    if state.exists():
        sys.exit(f"Setup already started here. Check {state} before running again.")
    if box is None:
        print("Corner Pocket | Choose this VM")
        box = choose("Box number: ", ["Box 1 — shared starting point",
                                      "Box 2 — lake house", "Box 3 — final machine"])
    if args.user and box != 1:
        parser.error("--user applies only to Box 1")
    for tool in ["sshd", "systemctl"] + (["adduser", "chpasswd", "ping"] if box > 1 else []):
        if not shutil.which(tool):
            sys.exit(f"Missing command: {tool}")
    address = range_ip()
    password = target = None
    if box == 1:
        account = shared_account(args.user if args.box is None else
                                 args.user or os.environ.get("SUDO_USER"))
        user = account.pw_name
    else:
        user, password = ((secrets.choice(USER_CHOICES), secrets.choice(PASSWORD_CHOICES))
                          if box == 2 else (USERNAME, USER_PASSWORD))
        try:
            pwd.getpwnam(user)
        except KeyError:
            pass
        else:
            sys.exit(f"Account {user} already exists. Use a fresh range VM.")
        if Path("/home", user).exists():
            sys.exit(f"Home directory already exists for {user}.")
        target = previous_ip(box)

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "files.zip"
        path.write_bytes(download(box))
        with ZipFile(path) as archive:
            if archive.testzip():
                sys.exit("Archive failed its integrity check.")
            names = archive.namelist()
        if box == 1:
            destination = Path(account.pw_dir)
            if any((destination / name).exists() for name in names):
                sys.exit("Box 1 files already exist. Setup stopped to avoid overwriting them.")
        state.mkdir(mode=0o700)
        (state / "status").write_text(f"Setting up Box {box} for {user}\n")
        if box > 1:
            run("adduser", "--disabled-password", "--gecos", "", user)
            account = pwd.getpwnam(user)
            destination = Path(account.pw_dir) / "Desktop"

        # Extract as the challenge user so the files belong to that account.
        os.chmod(path, 0o644)
        os.chmod(folder, 0o711)
        run(sys.executable, "-I", "-m", "zipfile", "-e", str(path), str(destination),
            cwd=account.pw_dir, user=account.pw_uid, group=account.pw_gid, extra_groups=[])

    configure_ssh(user)
    if box > 1:
        run("chpasswd", input=f"{user}:{password}\n")
    (state / "status").write_text(f"Box {box} ready for {user}\n")
    if box == 1:
        destination /= "AirBnB_MexWarStreets"
    elif box == 3:
        destination /= "Machine Level 3"
    summary(box, address, user, password, destination, target)



if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nStopped.")
    except (OSError, ValueError, BadZipFile, subprocess.CalledProcessError) as error:
        sys.exit(f"Corner Pocket: {error}")
