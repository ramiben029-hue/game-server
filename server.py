import socket
import threading
import json

clients = {}

def handle_client(conn, addr):
    room = None
    try:
        while True:
            data = conn.recv(1024).decode()
            if not data:
                break
            msg = json.loads(data)
            
            if msg["type"] == "join":
                room = msg["room"]
                if room not in clients:
                    clients[room] = []
                clients[room].append(conn)
                if len(clients[room]) == 2:
                    for c in clients[room]:
                        c.send(json.dumps({"type": "start"}).encode())
            
            elif msg["type"] == "relay":
                if room and room in clients:
                    for c in clients[room]:
                        if c != conn:
                            c.send(data.encode())
    except:
        pass
    finally:
        if room and room in clients:
            if conn in clients[room]:
                clients[room].remove(conn)
        conn.close()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("0.0.0.0", 8080))
server.listen()
print("Server running on port 8080")

while True:
    conn, addr = server.accept()
    threading.Thread(target=handle_client, args=(conn, addr)).start()
