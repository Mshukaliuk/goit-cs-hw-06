import http.server
import socketserver
import urllib.parse
import json
import socket


HTTP_HOST = '0.0.0.0'
HTTP_PORT = 3000


SOCKET_HOST = 'localhost'
SOCKET_PORT = 5000

class MyHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):

        if self.path == '/':
            self.send_html('index.html')
        elif self.path == '/message.html':
            self.send_html('message.html')
        elif self.path == '/style.css':
            self.send_static('style.css', 'text/css')
        elif self.path == '/logo.png':
            self.send_static_image('NOT A REAL FILE< ADD YOUR')
        else:
            self.send_html('error.html', 404)

    def do_POST(self):
        if self.path == '/submit_message':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            # Розбираємо дані форми
            parsed_data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            username = parsed_data.get('username', [''])[0]
            message = parsed_data.get('message', [''])[0]
            
            data_to_send = {
                'username': username,
                'message': message
            }
            
            print(f"Дані для відправки сокет-серверу: {data_to_send}")

            try:
               
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.connect((SOCKET_HOST, SOCKET_PORT))
                    s.sendall(json.dumps(data_to_send).encode('utf-8'))
                
                print("Дані успішно відправлено сокет-серверу.")
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'success'}).encode('utf-8'))
            except ConnectionRefusedError:
                print("Помилка: не вдалося підключитися до сокет-сервера. Переконайтеся, що він запущений.")
                self.send_response(503) 
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'error', 'message': 'Socket server is not available'}).encode('utf-8'))
            except Exception as e:
                print(f"Сталася несподівана помилка при відправці даних: {e}")
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'error', 'message': 'Internal server error'}).encode('utf-8'))
        else:
            self.send_html('error.html', 404)

    def send_html(self, filename, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        try:
            with open(filename, 'rb') as file:
                self.wfile.write(file.read())
        except FileNotFoundError:
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            with open('error.html', 'rb') as file:
                self.wfile.write(file.read())

    def send_static(self, filename, content_type):
        try:
            with open(filename, 'rb') as file:
                self.send_response(200)
                self.send_header('Content-type', content_type)
                self.end_headers()
                self.wfile.write(file.read())
        except FileNotFoundError:
            self.send_html('error.html', 404)
            
    def send_static_image(self, url):
        import requests
        try:
            response = requests.get(url, stream=True)
            if response.status_code == 200:
                self.send_response(200)
                self.send_header('Content-type', response.headers['Content-type'])
                self.end_headers()
                for chunk in response.iter_content(chunk_size=8192):
                    self.wfile.write(chunk)
            else:
                self.send_html('error.html', 404)
        except Exception:
            self.send_html('error.html', 404)

if __name__ == '__main__':
    handler_object = MyHandler
    my_server = socketserver.TCPServer((HTTP_HOST, HTTP_PORT), handler_object)

    print(f"Запуск HTTP-сервера на http://{HTTP_HOST}:{HTTP_PORT}")
    print("Щоб зупинити сервер, натисніть Ctrl+C")
    try:
        my_server.serve_forever()
    except KeyboardInterrupt:
        pass
    my_server.server_close()
    print("Сервер зупинено.")
