import socket
import json
from datetime import datetime, timezone

print("КЛИЕНТ 2 (второй пользователь)")

def get_utc_timestamp():
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')

def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client.connect(('localhost', 12345))
    except ConnectionRefusedError:
        print("запустите сервер")
        return

    print("1- отправить сообщение")
    print("2 - история сообщений")
    choice = input("выберите действие: ").strip()

    if choice == "1":
        sender = input("имя: ").strip()
        text = input("сообщение: ").strip()
        if not sender :
            print("имя и сообщение пустые")
            client.close()
            return

        msg = {
            "type": "NEW_MESSAGE",
            "sender": sender,
            "timestamp": get_utc_timestamp(),
            "payload": text
        }
        client.send(json.dumps(msg, ensure_ascii=False).encode('utf-8'))
        response = client.recv(1024).decode('utf-8')
        try:
            resp_obj = json.loads(response)
            print("ответ сервера:", resp_obj.get("payload", response))
        except json.JSONDecodeError:
            print("ответ сервера:", response)

    elif choice == "2":
        msg = {
            "type": "GET_HISTORY",
            "sender": "User",
            "timestamp": get_utc_timestamp(),
            "payload": ""
        }
        client.send(json.dumps(msg, ensure_ascii=False).encode('utf-8'))
        response = client.recv(8192).decode('utf-8')
        try:
            hist_obj = json.loads(response)
            print("\nИСТОРИЯ СООБЩЕНИЙ")
            print(hist_obj.get("payload", "нет данных"))
            print("----------------------------")
        except json.JSONDecodeError:
            print("получены сырые данные:", response)
    else:
        print("неверный выбор.")

    client.close()

if __name__ == "__main__":
    main()