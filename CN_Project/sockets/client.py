"""
client.py - connects to a server on port 9000, sends a message, prints the reply.

Usage:
    python client.py <server_ip> [message]

Examples:
    python client.py 127.0.0.1
    python client.py 192.168.0.108 "hello from my partner"
"""
import socket
import sys

PORT = 9000


def main():
    if len(sys.argv) < 2:
        print("Usage: python client.py <server_ip> [message]")
        sys.exit(1)

    server_ip = sys.argv[1]
    message = sys.argv[2] if len(sys.argv) > 2 else "Hello from client"

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.settimeout(5)

    try:
        client.connect((server_ip, PORT))
    except ConnectionRefusedError:
        print(f"Connection refused: nothing is listening on {server_ip}:{PORT}")
        sys.exit(1)
    except socket.timeout:
        print(f"Timed out: {server_ip}:{PORT} did not answer (a firewall may be blocking it)")
        sys.exit(1)
    except OSError as error:
        print(f"Could not connect: {error}")
        sys.exit(1)

    my_ip, my_port = client.getsockname()
    print(f"Connected: {my_ip}:{my_port} -> {server_ip}:{PORT}")

    client.sendall(message.encode())
    reply = client.recv(1024).decode()
    print(f"Server replied: {reply}")

    # Stay connected so you can run netstat and take a screenshot.
    input("Press Enter to close the connection...")
    client.close()


if __name__ == "__main__":
    main()
