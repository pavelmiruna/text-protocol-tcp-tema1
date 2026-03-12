import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024


class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "OK - record add"

    def get(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            return f"DATA {self.data[key]}"

    def remove(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            del self.data[key]
        return "OK value deleted"

    def update(self, key, value):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            self.data[key] = value
        return "Data updated"

    def list_all(self):
        with self.lock:
            if not self.data:
                return "DATA|"
            result = ",".join(f"{k}={v}" for k, v in self.data.items())
        return f"DATA|{result}"

    def count(self):
        with self.lock:
            return f"DATA {len(self.data)}"

    def clear(self):
        with self.lock:
            self.data.clear()
        return "all data deleted"

    def pop(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            value = self.data.pop(key)
        return f"DATA {value}"


state = State()


def process_command(command):
    parts = command.strip().split()

    if not parts:
        return "ERROR empty command"

    cmd = parts[0].upper()

    try:

        if cmd == "ADD":
            if len(parts) < 3:
                return "ERROR invalid parameters"
            key = parts[1]
            value = " ".join(parts[2:])
            return state.add(key, value)

        elif cmd == "GET":
            if len(parts) != 2:
                return "ERROR invalid parameters"
            return state.get(parts[1])

        elif cmd == "REMOVE":
            if len(parts) != 2:
                return "ERROR invalid parameters"
            return state.remove(parts[1])

        elif cmd == "UPDATE":
            if len(parts) < 3:
                return "ERROR invalid parameters"
            key = parts[1]
            value = " ".join(parts[2:])
            return state.update(key, value)

        elif cmd == "LIST":
            return state.list_all()

        elif cmd == "COUNT":
            return state.count()

        elif cmd == "CLEAR":
            return state.clear()

        elif cmd == "POP":
            if len(parts) != 2:
                return "ERROR invalid parameters"
            return state.pop(parts[1])

        elif cmd == "QUIT":
            return "QUIT"

        else:
            return "ERROR unknown command"

    except Exception as e:
        return f"ERROR {str(e)}"


def handle_client(client_socket):
    with client_socket:
        while True:
            data = client_socket.recv(BUFFER_SIZE)
            if not data:
                break

            command = data.decode().strip()

            response = process_command(command)

            if response == "QUIT":
                response = "Connection closed"
                msg = f"{len(response)} {response}".encode()
                client_socket.sendall(msg)
                break

            msg = f"{len(response)} {response}".encode()
            client_socket.sendall(msg)


def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()

        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            print(f"[SERVER] Connection from {addr}")

            threading.Thread(
                target=handle_client,
                args=(client_socket,),
                daemon=True
            ).start()


if __name__ == "__main__":
    start_server()