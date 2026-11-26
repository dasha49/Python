
import json
import math
import socket
import threading

HOST = "127.0.0.1"
PORT = 5000

positions = {}
clients = {}
state_lock = threading.Lock()


def send_json(client_socket, message):
    data = (json.dumps(message, ensure_ascii=False) + "\n").encode("utf-8")
    with clients[client_socket]["send_lock"]:
        client_socket.sendall(data)


def broadcast(message, exclude=None):
    with state_lock:
        recipients = list(clients.keys())

    for client_socket in recipients:
        if client_socket is exclude:
            continue
        try:
            send_json(client_socket, message)
        except (OSError, KeyError):
            pass


def valid_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def handle_client(client_socket, address):
    name = None
    print(f"[ПІДКЛЮЧЕННЯ] {address}")

    try:
        with client_socket.makefile("r", encoding="utf-8") as reader:
            first_line = reader.readline()

            if not first_line:
                return

            try:
                first_message = json.loads(first_line)
            except json.JSONDecodeError:
                client_socket.sendall(
                    (json.dumps({"type": "error", "message": "Некоректний JSON"}) + "\n").encode("utf-8")
                )
                return

            if not isinstance(first_message, dict) or first_message.get("type") != "join":
                client_socket.sendall(
                    (json.dumps({"type": "error", "message": "Першим повідомленням має бути join"}) + "\n").encode("utf-8")
                )
                return

            requested_name = first_message.get("name")

            if not isinstance(requested_name, str) or not requested_name.strip():
                client_socket.sendall(
                    (json.dumps({"type": "error", "message": "Ім'я не може бути порожнім"}) + "\n").encode("utf-8")
                )
                return

            requested_name = requested_name.strip()

            with state_lock:
                if requested_name in positions:
                    client_socket.sendall(
                        (json.dumps({"type": "error", "message": "Це ім'я вже використовується"}) + "\n").encode("utf-8")
                    )
                    return

                name = requested_name
                clients[client_socket] = {
                    "name": name,
                    "send_lock": threading.Lock()
                }
                positions[name] = (0.0, 0.0)

                current_positions = {
                    user: {"x": xy[0], "y": xy[1]}
                    for user, xy in positions.items()
                }

            send_json(client_socket, {
                "type": "welcome",
                "name": name,
                "positions": current_positions
            })

            broadcast({
                "type": "user_joined",
                "name": name,
                "x": 0.0,
                "y": 0.0
            }, exclude=client_socket)

            print(f"[ВХІД] {name}")

            for line in reader:
                if not line.strip():
                    continue

                try:
                    message = json.loads(line)
                except json.JSONDecodeError:
                    send_json(client_socket, {
                        "type": "error",
                        "message": "Некоректний JSON"
                    })
                    continue

                if not isinstance(message, dict):
                    send_json(client_socket, {
                        "type": "error",
                        "message": "Повідомлення має бути JSON-об'єктом"
                    })
                    continue

                message_type = message.get("type")

                if message_type == "move":
                    x = message.get("x")
                    y = message.get("y")

                    if not valid_number(x) or not valid_number(y):
                        send_json(client_socket, {
                            "type": "error",
                            "message": "Координати мають бути числами"
                        })
                        continue

                    with state_lock:
                        positions[name] = (float(x), float(y))

                    broadcast({
                        "type": "update",
                        "name": name,
                        "x": float(x),
                        "y": float(y)
                    }, exclude=client_socket)

                    print(f"[РУХ] {name}: ({x}, {y})")

                elif message_type == "chat":
                    text = message.get("text")

                    if not isinstance(text, str) or not text.strip():
                        send_json(client_socket, {
                            "type": "error",
                            "message": "Текст не може бути порожнім"
                        })
                        continue

                    broadcast({
                        "type": "chat",
                        "name": name,
                        "text": text.strip()
                    })

                else:
                    send_json(client_socket, {
                        "type": "error",
                        "message": "Невідомий тип повідомлення"
                    })

    except (ConnectionResetError, BrokenPipeError, OSError) as error:
        print(f"[З'ЄДНАННЯ] {name or address}: {error}")

    finally:
        with state_lock:
            if name is not None:
                positions.pop(name, None)
            clients.pop(client_socket, None)

        try:
            client_socket.close()
        except OSError:
            pass

        if name is not None:
            broadcast({"type": "user_left", "name": name})
            print(f"[ВИХІД] {name}")


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print(f"Сервер запущено: {HOST}:{PORT}")
    print("Очікування клієнтів...")

    try:
        while True:
            client_socket, address = server.accept()

            thread = threading.Thread(
                target=handle_client,
                args=(client_socket, address),
                daemon=True
            )
            thread.start()

    except KeyboardInterrupt:
        print("\nСервер зупиняється...")

    finally:
        server.close()


if __name__ == "__main__":
    start_server()
