import json
import mimetypes
import pathlib
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
from datetime import datetime
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader('templates'))

class HttpHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        pr_url = urllib.parse.urlparse(self.path)
        if pr_url.path == '/':
            self.render_template('index.html')
        elif pr_url.path == '/message':
            self.render_template('message.html')
        elif pr_url.path == '/read':
            # Читаємо дані для передачі в шаблон
            messages = self.get_from_json()
            self.render_template('read.html', messages=messages)
        else:
            file_path = pathlib.Path('static').joinpath(pr_url.path[1:])
            if file_path.exists():
                self.send_static(file_path)
            else:
                self.render_template('error.html', status=404)

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        payload = urllib.parse.parse_qs(post_data)
        data_dict = {key: value[0] for key, value in payload.items()}
        
        self.save_to_json(data_dict)
        
        self.send_response(302)
        self.send_header('Location', '/read')
        self.end_headers()

    def get_from_json(self):
        file_path = pathlib.Path('storage/data.json')
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return {}
        return {}

    def save_to_json(self, new_data):
        file_path = pathlib.Path('storage/data.json')
        file_path.parent.mkdir(exist_ok=True)
        
        data = self.get_from_json()
        timestamp = str(datetime.now())
        data[timestamp] = new_data

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def render_template(self, filename, status=200, **context):
        self.send_response(status)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        template = env.get_template(filename)
        # Тепер ми передаємо context (дані) у шаблон
        self.wfile.write(template.render(**context).encode('utf-8'))

    def send_static(self, file_path):
        self.send_response(200)
        mt = mimetypes.guess_type(file_path)
        if mt:
            self.send_header("Content-type", mt[0])
        else:
            self.send_header("Content-type", 'text/plain')
        self.end_headers()
        with open(file_path, 'rb') as file:
            self.wfile.write(file.read())

def run(server_class=HTTPServer, handler_class=HttpHandler):
    server_address = ('', 3000) # ПОРТ 3000
    http = server_class(server_address, handler_class)
    try:
        print("Server running on port 3000...")
        http.serve_forever()
    except KeyboardInterrupt:
        http.server_close()

if __name__ == '__main__':
    run()