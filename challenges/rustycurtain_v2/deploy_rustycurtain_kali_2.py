#!/usr/bin/env python3
"""
CTF RustyCurtain Deployer (high-port FTP/SSH) — Kali trial of Computer 2.

Copied from deploy_rustycurtain_2.py for a CYBER.ORG Kali VM.
The range Kali account is "kali" (default password "password"), not "ubuntu".
"""
import os
import getpass
import random
import subprocess
import sys
import zipfile
import shutil
import logging
import hashlib
from pathlib import Path

# -----------------------------------------------------------------------------
# Logging Setup
# -----------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# -----------------------------------------------------------------------------
# Box ZIPs beside this script
# -----------------------------------------------------------------------------
BOX_HASHES = {
    "nikoli.zip": "a7213b3d36c7867a2250de2a6ae9c72c11c886ddf4a80110697673da6118d11d",
    "yuri.zip": "bde497d759ef45c7e0d22235f5e923f102bb8e22ca019dfdc3b3f80c3f34e832",
}

# Challenges folder containing the ZIP files
CHALLENGES_DIR = os.path.dirname(os.path.abspath(__file__))

# -----------------------------------------------------------------------------
# User/Password Constants
# -----------------------------------------------------------------------------
NIKOLI_USER = "nikoli"
NIKOLI_PASS = "t3sL@"

YURI_USER   = "yuri"
YURI_PASS   = "Vostok1"

# -----------------------------------------------------------------------------
# High-port range for random FTP & SSH
# -----------------------------------------------------------------------------
PORT_LOW  = 21000
PORT_HIGH = 24000

# -----------------------------------------------------------------------------
# Subprocess Helper
# -----------------------------------------------------------------------------
def run_command(cmd, exit_on_fail=True):
    """
    Runs a shell command. If 'exit_on_fail' is True and the command fails,
    we log an error and exit. Otherwise, we log a warning and continue.
    Returns stdout on success, or '' on fail if exit_on_fail=False.
    """
    logging.debug(f"Running command: {cmd}")
    proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if proc.returncode != 0:
        stderr_str = proc.stderr.strip()
        logging.debug(f"STDERR: {stderr_str}")
        if exit_on_fail:
            logging.error(f"Command failed: {cmd}")
            sys.exit(1)
        else:
            logging.warning(f"Command failed (continuing anyway): {cmd}")
            return ""
    return proc.stdout

# -----------------------------------------------------------------------------
# ZIP verification
# -----------------------------------------------------------------------------
def prepare_archives(script_dir):
    """Stop before setup if a box ZIP is missing or differs from the tested ZIP."""
    script_dir = Path(script_dir)
    for filename, expected_hash in BOX_HASHES.items():
        archive = script_dir / filename
        if not archive.is_file():
            raise RuntimeError(f'{filename}: missing from {script_dir}')
        if hashlib.sha256(archive.read_bytes()).hexdigest() != expected_hash:
            raise RuntimeError(f'{filename}: checksum mismatch')
    return script_dir


def prompt_set_root_password():
    first = getpass.getpass('Enter NEW root password: ')
    second = getpass.getpass('Confirm NEW root password: ')
    if not first or first != second:
        raise RuntimeError('Root passwords are empty or do not match')
    subprocess.run(['chpasswd'], input=f'root:{first}\n', text=True, check=True)
    logging.info('Root password updated.')

# -----------------------------------------------------------------------------
# User Management
# -----------------------------------------------------------------------------
def user_exists(username):
    """
    Return True if 'username' exists, False otherwise.
    """
    proc = subprocess.run(["id", username], capture_output=True, text=True)
    return (proc.returncode == 0)

def create_user(username, password):
    """
    Create user if needed, set password, remove from sudo group if present.
    """
    logging.info(f"Ensuring user '{username}' exists...")

    if not user_exists(username):
        logging.info(f"Creating user '{username}'...")
        run_command(f"sudo useradd -m -s /bin/bash {username}", exit_on_fail=False)
    else:
        logging.info(f"User '{username}' already exists. Skipping creation.")

    logging.info(f"Setting password for user '{username}'...")
    run_command(f"echo '{username}:{password}' | sudo chpasswd", exit_on_fail=False)

    # Ensure user isn't in sudo
    logging.info(f"Removing '{username}' from any 'sudo' group membership...")
    run_command(f"sudo deluser {username} sudo", exit_on_fail=False)

# -----------------------------------------------------------------------------
# Directory-Finder (case-insensitive)
# -----------------------------------------------------------------------------
def find_subdir_case_insensitive(base_dir, target):
    """
    Searches 'base_dir' recursively for a folder whose name matches 'target'
    (case-insensitive). Returns the path to that folder if found, else None.
    """
    for root, dirs, files in os.walk(base_dir):
        for d in dirs:
            if d.lower() == target.lower():
                return os.path.join(root, d)
    return None

# -----------------------------------------------------------------------------
# Extraction for nikoli.zip (FTP)
# -----------------------------------------------------------------------------
def extract_nikoli_zip(zip_file, dest_path):
    """
    Extracts nikoli.zip to a temp folder, searches for 'ftp' dir anywhere,
    and moves its contents into /srv/ftp (dest_path).
    """
    if not os.path.isfile(zip_file):
        logging.warning(f"ZIP file '{zip_file}' not found. Skipping extraction.")
        return

    logging.info(f"Extracting {zip_file} -> temp folder, looking for 'ftp' dir...")

    tmp_dir = "/tmp/nikoli_extract"
    if os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir)
    os.makedirs(tmp_dir)

    with zipfile.ZipFile(zip_file, 'r') as zf:
        zf.extractall(tmp_dir)

    # Find 'ftp' (case-insensitive)
    ftp_dir = find_subdir_case_insensitive(tmp_dir, "ftp")
    if ftp_dir and os.path.isdir(ftp_dir):
        logging.info(f"Found ftp folder: {ftp_dir} -- moving contents to {dest_path}")
        os.makedirs(dest_path, exist_ok=True)
        for item in os.listdir(ftp_dir):
            src = os.path.join(ftp_dir, item)
            dst = os.path.join(dest_path, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
    else:
        logging.warning(f"No 'ftp' folder found anywhere in {zip_file}.")

    shutil.rmtree(tmp_dir)

# -----------------------------------------------------------------------------
# Extraction for yuri.zip (Desktop & firefox)
# -----------------------------------------------------------------------------
def extract_yuri_zip(zip_file, yuri_home, home_root='/home'):
    """
    Extracts yuri.zip, searches for 'Desktop' and 'firefox' dirs anywhere,
    and moves their contents to:
      Desktop => /home/yuri/Desktop
      firefox => /home/yuri/.mozilla/firefox
    """
    if not os.path.isfile(zip_file):
        logging.warning(f"ZIP file '{zip_file}' not found. Skipping extraction.")
        return

    logging.info(f"Extracting {zip_file} -> temp folder, looking for Desktop & firefox...")

    tmp_dir = "/tmp/yuri_extract"
    if os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir)
    os.makedirs(tmp_dir)

    with zipfile.ZipFile(zip_file, 'r') as zf:
        zf.extractall(tmp_dir)

    # Ensure Desktop & firefox paths exist
    desktop_path = os.path.join(home_root, yuri_home, "Desktop")
    firefox_path = os.path.join(home_root, yuri_home, ".mozilla", "firefox")
    os.makedirs(desktop_path, exist_ok=True)
    os.makedirs(firefox_path, exist_ok=True)

    # 1) Find 'Desktop' folder
    desktop_dir = find_subdir_case_insensitive(tmp_dir, "desktop")
    if desktop_dir and os.path.isdir(desktop_dir):
        logging.info(f"Found Desktop folder: {desktop_dir} -- moving contents into {desktop_path}")
        for item in os.listdir(desktop_dir):
            src = os.path.join(desktop_dir, item)
            dst = os.path.join(desktop_path, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
    else:
        logging.warning(f"No 'Desktop' folder found anywhere in {zip_file}.")

    # 2) Find 'firefox' folder
    firefox_dir = find_subdir_case_insensitive(tmp_dir, "firefox")
    if firefox_dir and os.path.isdir(firefox_dir):
        logging.info(f"Found firefox folder: {firefox_dir} -- moving contents into {firefox_path}")
        for item in os.listdir(firefox_dir):
            src = os.path.join(firefox_dir, item)
            dst = os.path.join(firefox_path, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
    else:
        logging.warning(f"No 'firefox' folder found anywhere in {zip_file}.")

    shutil.rmtree(tmp_dir)

    # Fix ownership
    run_command(f"sudo chown -R {yuri_home}:{yuri_home} {desktop_path}", exit_on_fail=False)
    run_command(f"sudo chown -R {yuri_home}:{yuri_home} {os.path.join(home_root, yuri_home, '.mozilla')}", exit_on_fail=False)

# -----------------------------------------------------------------------------
# FTP Setup (Random High Port)
# -----------------------------------------------------------------------------
def setup_ftp_on_random_port():
    random_port = random.randint(PORT_LOW, PORT_HIGH)
    logging.info("[FTP] Installing vsftpd + net-tools...")
    run_command("sudo apt-get update -y")
    run_command("sudo apt-get install -y vsftpd net-tools")

    logging.info("[FTP] Stopping vsftpd if running...")
    run_command("sudo systemctl stop vsftpd", exit_on_fail=False)

    vsftpd_conf = "/etc/vsftpd.conf"
    # Remove old references
    patterns = ["listen_port", "^listen=", "^listen_ipv6=", "^anonymous_enable"]
    for pat in patterns:
        run_command(f"sudo sed -i '/{pat}/d' {vsftpd_conf}", exit_on_fail=False)
        run_command(f"sudo sed -i '/#{pat}/d' {vsftpd_conf}", exit_on_fail=False)

    # Append new lines
    logging.info(f"[FTP] Configuring vsftpd on port {random_port} (anonymous).")
    conf_lines = [
        "listen=YES",
        "listen_ipv6=NO",
        f"listen_port={random_port}",
        "anonymous_enable=YES"
    ]
    for line in conf_lines:
        run_command(f"echo '{line}' | sudo tee -a {vsftpd_conf}", exit_on_fail=False)

    run_command("sudo systemctl enable vsftpd")
    run_command("sudo systemctl restart vsftpd")

    logging.info(f"[FTP] Verifying vsftpd on port {random_port}...")
    net_check = run_command("sudo netstat -tulnp || sudo ss -tulnp", exit_on_fail=False)
    if f":{random_port}" not in net_check:
        logging.warning("[FTP] vsftpd not detected on that port (could be IPv6 or config).")

    return random_port

# -----------------------------------------------------------------------------
# SSH Setup (Random High Port)
# -----------------------------------------------------------------------------
def setup_ssh_on_random_port():
    random_port = random.randint(PORT_LOW, PORT_HIGH)
    logging.info("[SSH] Installing OpenSSH server + net-tools...")
    run_command("sudo apt-get update -y")
    run_command("sudo apt-get install -y openssh-server net-tools")

    sshd_conf = "/etc/ssh/sshd_config"
    logging.info("[SSH] Removing old 'Port' lines...")
    run_command(f"sudo sed -i '/^Port /d' {sshd_conf}", exit_on_fail=False)
    run_command(f"sudo sed -i '/^#Port /d' {sshd_conf}", exit_on_fail=False)

    logging.info(f"[SSH] Setting random SSH port: {random_port}")
    run_command(f"echo 'Port {random_port}' | sudo tee -a {sshd_conf}", exit_on_fail=False)

    logging.info("[SSH] Enabling password authentication...")
    run_command(f"sudo sed -i 's/^#PasswordAuthentication no/PasswordAuthentication yes/' {sshd_conf}", exit_on_fail=False)
    run_command(f"sudo sed -i 's/^PasswordAuthentication no/PasswordAuthentication yes/' {sshd_conf}", exit_on_fail=False)

    # OpenSSH uses the first value it finds. A file in sshd_config.d is
    # included before the main file on current Kali, so the high port and
    # password login have to be written there too.
    dropin_dir = "/etc/ssh/sshd_config.d"
    os.makedirs(dropin_dir, exist_ok=True)
    for name in os.listdir(dropin_dir):
        path = os.path.join(dropin_dir, name)
        if os.path.isfile(path):
            run_command(f"sudo sed -i '/^Port /d' {path}", exit_on_fail=False)
            run_command(f"sudo sed -i '/^#Port /d' {path}", exit_on_fail=False)
    dropin = os.path.join(dropin_dir, "00-rustycurtain.conf")
    with open(dropin, "w") as f:
        f.write(f"Port {random_port}\nPasswordAuthentication yes\n")
    logging.info("Wrote %s", dropin)

    run_command("sudo systemctl enable ssh")
    run_command("sudo systemctl restart ssh")

    logging.info(f"[SSH] Verifying SSH on port {random_port}...")
    net_check = run_command("sudo netstat -tulnp || sudo ss -tulnp", exit_on_fail=False)
    if f":{random_port}" not in net_check:
        logging.warning(f"[SSH] Not detected on port {random_port}. Check logs if needed.")

    return random_port

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
def main():
    if os.geteuid() != 0:
        raise RuntimeError('Run this script with sudo.')
    archive_folder = prepare_archives(CHALLENGES_DIR)

    logging.info("Set a new private password for the kali account before setup.")
    logging.info("On a fresh CYBER.ORG Kali VM the current password is: password")
    subprocess.run(["passwd", "kali"], check=True)
    # 1) Use the staged ZIPs beside this script; create users without sudo access.
    create_user(NIKOLI_USER, NIKOLI_PASS)
    create_user(YURI_USER, YURI_PASS)

    # 2) Set up FTP on random port, then extract nikoli.zip => /srv
    ftp_port = setup_ftp_on_random_port()
    extract_nikoli_zip(str(archive_folder / 'nikoli.zip'), "/srv/ftp")

    # 3) Set up SSH on random port, then extract yuri.zip => Desktop & firefox
    ssh_port = setup_ssh_on_random_port()
    extract_yuri_zip(str(archive_folder / 'yuri.zip'), YURI_USER)

    # 5) Final info
    logging.info("---------------------------------------------------")
    logging.info("CTF2 Setup Complete! Sudo for 'kali' is preserved.")
    logging.info(f"FTP (anonymous) on high port {ftp_port}")
    logging.info(f"SSH for user '{YURI_USER}' on high port {ssh_port} (pass: {YURI_PASS})")
    logging.info("Users 'nikoli' and 'yuri' have no sudo privileges.")
    logging.info("---------------------------------------------------")
    prompt_set_root_password()

if __name__ == "__main__":
    main()
