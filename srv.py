import http.server,os
os.chdir('/home/claude/town')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
http.server.ThreadingHTTPServer(('127.0.0.1',8123),H).serve_forever()
