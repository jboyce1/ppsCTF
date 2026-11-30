"""Send Box 1's classroom login to the instructor's capture VM over plain TCP."""
import getpass
import ipaddress
import socket
import time


def send_clue(username, password):
    while True:
        try:
            target = str(ipaddress.IPv4Address(input("Kali capture VM IPv4: ").strip()))
            break
        except ipaddress.AddressValueError:
            print("Enter Kali's IPv4 address.")

    print(f"Sending to {target}:9001 every 10 seconds. Leave this running. Ctrl+C stops it.")
    try:
        while True:
            try:
                with socket.create_connection((target, 9001), timeout=4) as stream:
                    host = stream.getsockname()[0]
                    message = (f"CATCH ME - BOX 1\r\nHost: {host}\r\n"
                               f"Username: {username}\r\nPassword: {password}\r\n\r\n")
                    while True:
                        stream.sendall(message.encode("utf-8"))
                        print("Box 1 login sent.", flush=True)
                        time.sleep(10)
            except OSError as exc:
                print(f"TCP/9001: {exc}. Retrying in 10 seconds.", flush=True)
                time.sleep(10)
    except KeyboardInterrupt:
        print("\nBox 1 sender stopped.")


if __name__ == "__main__":
    user = input("Generated Box 1 username: ").strip()
    password = getpass.getpass("Generated Box 1 password: ")
    if not user or not password:
        raise SystemExit("Enter the challenge login printed by Box 1 setup.")
    send_clue(user, password)
