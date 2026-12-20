"""
http://127.0.0.1:5000 dont forget idiot!
"""

from livereload import Server

from app import app

app.debug = True

server = Server(app.wsgi_app)
server.watch("public/")
server.watch("app.py")
server.serve(host="127.0.0.1", port=5000)
