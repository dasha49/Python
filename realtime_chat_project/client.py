
import json
import socket
import threading

HOST = "127.0.0.1"
PORT = 5000


def send_json(client_socket, message):
    data = (json.dumps(message, ensure_ascii=False) + "\n").encode("utf-8")
    client_socket.sendall(data)


def receive_messages(client_socket):
    try:
        with client_socket.makefile("r", encoding="utf-8") as reader:
            for line in reader:
                try:
                    message = json.loads(line)
                except json.JSONDecodeError:
                    print("\n[ПОМИЛКА] Некоректний JSON")
                    continue

                message_type = message.get("type")

                if message_type == "welcome":
                    print(f"\nВітаю, {message['name']}!")
                    print("Поточні користувачі:")

                    for user, coordinates in message["positions"].items():
                        print(
                            f"  {user}: "
                            f"({coordinates['x']}, {coordinates['y']})"
                        )

                elif message_type == "update":
                    print(
                        f"\n[РУХ] {message['name']} тепер у точці "
                        f"({message['x']}, {message['y']})"
                    )

                elif message_type == "user_joined":
                    print(f"\n[ВХІД] {message['name']} приєднався")

                elif message_type == "user_left":
                    print(f"\n[ВИХІД] {message['name']} відключився")

                elif message_type == "chat":
                    print(f"\n[ЧАТ] {message['name']}: {message['text']}")

                elif message_type == "error":
                    print(f"\n[ПОМИЛКА] {message['message']}")

    except (ConnectionResetError, OSError):
        print("\nЗ'єднання із сервером втрачено.")

    finally:
        print("Отримання повідомлень завершено.")


def start_client():
    name = input("Введіть своє ім'я: ").strip()

    if not name:
        print("Ім'я не може бути порожнім.")
        return

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client_socket.connect((HOST, PORT))

        send_json(client_socket, {
            "type": "join",
            "name": name
        })

        receiver = threading.Thread(
            target=receive_messages,
            args=(client_socket,),
            daemon=True
        )
        receiver.start()

        print("\nКоманди:")
        print("/move 12.5 33.8 - змінити координати")
        print("/chat Привіт! - надіслати повідомлення")
        print("/quit - вийти")
        print("Звичайний текст також надсилається в чат.\n")

        while True:
            command = input("> ").strip()

            if command == "/quit":
                break

            elif command.startswith("/move "):
                parts = command.split()

                if len(parts) != 3:
                    print("Формат: /move x y")
                    continue

                try:
                    x = float(parts[1])
                    y = float(parts[2])

                    send_json(client_socket, {
                        "type": "move",
                        "x": x,
                        "y": y
                    })

                except ValueError:
                    print("Координати повинні бути числами.")

            elif command.startswith("/chat "):
                text = command[len("/chat "):].strip()

                send_json(client_socket, {
                    "type": "chat",
                    "text": text
                })

            elif command:
                send_json(client_socket, {
                    "type": "chat",
                    "text": command
                })

    except ConnectionRefusedError:
        print("Не вдалося підключитися. Спочатку запустіть сервер.")

    except (OSError, BrokenPipeError) as error:
        print(f"Помилка з'єднання: {error}")

    finally:
        client_socket.close()
        print("Клієнт завершив роботу.")


if __name__ == "__main__":
    start_client()
