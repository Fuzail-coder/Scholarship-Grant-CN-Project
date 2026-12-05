"""
server.py - TCP server on port 9000.
Accepts a client, prints the client's IP:port, replies LOCAL or REMOTE.

Usage:
    python server.py                 (binds to 127.0.0.1)
    python server.py 127.0.0.1       (loopback only)
    python server.py 0.0.0.0         (every network interface)
"""
import socket
import sys

PORT = 9000


def get_own_ips():
    """Every IP address that belongs to this PC."""
    ips = {"127.0.0.1"}

    # The IP this PC uses on the network (no packet is actually sent).
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("8.8.8.8", 80))
        ips.add(probe.getsockname()[0])
    except OSError:
        pass
    finally:
        probe.close()

    # Any other addresses the PC knows about.
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass

    return ips


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    own_ips = get_own_ips()

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, PORT))
    server.listen()

    print(f"Server bound to {host}:{PORT}")
    print(f"This PC's own IPs: {sorted(own_ips)}")
    print("Waiting for clients... (Ctrl+C to stop)\n")

    try:
        while True:
            conn, (client_ip, client_port) = server.accept()
            verdict = "LOCAL" if client_ip in own_ips else "REMOTE"
            print(f"Connection from {client_ip}:{client_port} -> {verdict}")

            with conn:
                data = conn.recv(1024)
                if data:
                    print(f"  Message: {data.decode(errors='replace')}")
                conn.sendall(verdict.encode())

                # Keep the connection open until the client closes it,
                # so you can show it with netstat while it is connected.
                conn.settimeout(120)
                try:
                    while conn.recv(1024):
                        pass
                except (socket.timeout, ConnectionError):
                    pass
            print("  Client disconnected\n")
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.close()


if __name__ == "__main__":
    main()