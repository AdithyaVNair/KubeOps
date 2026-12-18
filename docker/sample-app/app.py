import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class SampleAppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/healthz':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'ok', 'service': 'kubeops-sample-app'}).encode('utf-8'))
            return

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        payload = {
            'service': 'kubeops-sample-app',
            'version': os.environ.get('APP_VERSION', '1.0.0'),
            'hostname': os.environ.get('HOSTNAME', 'unknown'),
        }
        self.wfile.write(json.dumps(payload).encode('utf-8'))

    def log_message(self, format, *args):
        return


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8080'))
    server = HTTPServer(('0.0.0.0', port), SampleAppHandler)
    print(f'kubeops-sample-app listening on :{port}', flush=True)
    server.serve_forever()
