import time
import socket
import threading
import json
from datetime import datetime, timezone

LOG_FILE = "message_log.txt"

def get_utc_timestamp():
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')

def handle_client(conn, addr):
    try:
        data = conn.recv(4096).decode('utf-8')
        if not data :
            return

        print(f"[{addr}] получено: {data}")
        msg = json.loads(data)

        if msg["type"] == "NEW_MESSAGE":
            log_entry = f"[{msg['timestamp']}] {msg['sender']}: {msg['payload']}\n"
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(log_entry)
            response = {"type": "ACK", "payload": "сообщение получено"}
            conn.send(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif msg["type"] == "GET_HISTORY":
            try:
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    history = f.read()
            except FileNotFoundError:
                history = "история пуста."
            resp = {
                "type": "HISTORY_RESPONSE",
                "sender": "Server",
                "timestamp": get_utc_timestamp(),
                "payload": history
            }
            conn.send(json.dumps(resp, ensure_ascii=False).encode('utf-8'))
            time.sleep(0.1)

    except json.JSONDecodeError:
        error_msg = {"error": "некорректный JSON"}
        conn.send(json.dumps(error_msg, ensure_ascii=False).encode('utf-8'))
    except Exception as e:
        print(f"ошибка при обработке клиента {addr}: {e}")
    finally:
        conn.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('localhost', 12345))
    server.listen(5)
    print("сервер запущен")

    try:
        while True:
            conn, addr = server.accept()
            print(f"новое подключение: {addr}")
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.daemon = True  
            thread.start()
    except KeyboardInterrupt:
        print("\nсервер остановлен.")
    finally:
        server.close()

if __name__ == "__main__":
    main()