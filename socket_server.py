import socket
import json
from datetime import datetime
from pymongo import MongoClient



HOST = 'localhost'
PORT = 5000
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "web_data"
COLLECTION_NAME = "messages"

def save_to_mongodb(data):
    try:
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        collection = db[COLLECTION_NAME]
        
        data['date'] = datetime.now().isoformat()
        
        collection.insert_one(data)
        print(f"Дані успішно збережено в MongoDB: {data}")
    except Exception as e:
        print(f"Помилка підключення або збереження в MongoDB: {e}")
    finally:
        if 'client' in locals() and client:
            client.close()

def run_socket_server():
    print("Запуск сокет-сервера на порту 5000...")
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print("Сокет-сервер слухає...")

        while True:
            conn, addr = s.accept()
            with conn:
                print(f"Підключення від: {addr}")
                
                data_buffer = b""
                while True:
                    data = conn.recv(1024)
                    if not data:
                        break
                    data_buffer += data
                
                if data_buffer:
                    try:
                        # Декодуємо байт-рядок у словник
                        received_data = json.loads(data_buffer.decode('utf-8'))
                        print(f"Отримані дані: {received_data}")
                        save_to_mongodb(received_data)
                    except json.JSONDecodeError:
                        print("Помилка декодування JSON. Отримані дані не є дійсним JSON.")
                    except Exception as e:
                        print(f"Сталася несподівана помилка: {e}")

if __name__ == '__main__':
    run_socket_server()
