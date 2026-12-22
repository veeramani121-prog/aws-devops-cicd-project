from http.server import BaseHTTPRequestHandler, HTTPServer

class MyServer(BaseHTTPRequestHandler):

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()

        self.wfile.write(
            b"Welcome to AWS DevOps CI/CD Project!"
        )

server = HTTPServer(("0.0.0.0", 8000), MyServer)

print("Server running on port 8000")

server.serve_forever()