import argparse
import time
import socket
import threading
import requests
import os


class HTTPSender:
    def __init__(self, input_file, port):
        self.input_file = input_file
        self.port = port
        self.clients = []
        self.last_line_read = 0

        # Налаштування TCP сервера
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(('0.0.0.0', self.port))
        self.server.listen(5)

        print(f"HTTP Sender: '{self.input_file}' | port: {self.port}")
        print(f"TCP Server on port {self.port}")

    def accept_clients(self):
        while True:
            client, addr = self.server.accept()
            self.clients.append(client)
            print(f"Client connected. Total: {len(self.clients)}")

    def broadcast_to_clients(self, data):
        if not self.clients:
            return

        message = (data + "\n").encode('utf-8')
        for client in self.clients[:]:
            try:
                client.sendall(message)
            except Exception:
                self.clients.remove(client)

    def send_gps_data(self, record):
        print(f">>> httpbin.org: \"{record}\"")
        try:
            payload = {'gps_data': record}
            response = requests.post("https://httpbin.org/post", data=payload)
            if response.status_code == 200:
                print("<<< OK")
            else:
                print(f"Error: HTTP {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Error: {e}")

    def check_and_send_new_lines(self):
        while True:
            if os.path.exists(self.input_file):
                with open(self.input_file, 'r', encoding="utf-8") as file:
                    lines = file.readlines()
                    if len(lines) > self.last_line_read:
                        for line in lines[self.last_line_read:]:
                            line = line.strip()
                            if line:
                                self.send_gps_data(line)
                                self.broadcast_to_clients(line)
                        self.last_line_read = len(lines)
            time.sleep(2)

    def run(self):
        threading.Thread(target=self.accept_clients, daemon=True).start()
        self.check_and_send_new_lines()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HTTP Sender")
    parser.add_argument("-i", "--input", default="gps_log.txt", help="Input file (default: gps_log.txt)")
    parser.add_argument("-p", "--port", type=int, default=5555, help="TCP port (default: 5555)")
    args = parser.parse_args()

    sender = HTTPSender(args.input, args.port)
    sender.run()