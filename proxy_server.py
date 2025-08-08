"""
Minimal HTTP Proxy Server
------------------------
Listens on localhost:8888, forwards HTTP requests, and relays responses.
Usage:
    python proxy_server.py
    curl.exe --proxy 127.0.0.1:8888 http://example.com
"""

import socket

PORT = 8888
BUFFER_SIZE = 4096

def extract_host_port(request_bytes):
    """Extract host and port from HTTP Host header."""
    try:
        lines = request_bytes.split(b'\r\n')
        for line in lines:
            if line.lower().startswith(b'host:'):
                host_line = line.decode().split(':', 1)[1].strip()
                if ':' in host_line:
                    host, port = host_line.split(':')
                    print(f"[Proxy] Parsed host: {host.strip()}, port: {port}")
                    return host.strip(), int(port)
                print(f"[Proxy] Parsed host: {host_line}, port: 80 (default)")
                return host_line, 80
    except Exception as e:
        print(f"[Proxy] Error parsing host header: {e}")
    return None, None


def handle_client(client_sock):
    """Process a single client connection."""
    try:
        print("[Proxy] Waiting to receive request from client...")
        request = b''
        while True:
            data = client_sock.recv(BUFFER_SIZE)
            if not data:
                break
            request += data
            if b'\r\n\r\n' in request:
                break
        print(f"[Proxy] Received request from client:\n{request.decode(errors='ignore')}")
        host, port = extract_host_port(request)
        if not host:
            print("[Proxy] No valid host found. Closing client connection.")
            client_sock.close()
            return
        print(f"[Proxy] Connecting to destination server {host}:{port}...")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as dest_sock:
            dest_sock.connect((host, port))
            print("[Proxy] Forwarding request to destination server...")
            dest_sock.sendall(request)
            print("[Proxy] Relaying response back to client...")
            while True:
                response = dest_sock.recv(BUFFER_SIZE)
                if not response:
                    break
                print(f"[Proxy] Received {len(response)} bytes from server.")
                client_sock.sendall(response)
        print("[Proxy] Finished relaying response. Closing client connection.")
    except Exception as e:
        print(f"[Proxy] Error: {e}")
    finally:
        client_sock.close()


def main():
    print(f"[Proxy] Proxy listening on 127.0.0.1:{PORT}")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind(('127.0.0.1', PORT))
        server_sock.listen(10)
        while True:
            print("[Proxy] Waiting for client connection...")
            client_sock, addr = server_sock.accept()
            print(f"[Proxy] Accepted connection from {addr}")
            handle_client(client_sock)


if __name__ == "__main__":
    main()

