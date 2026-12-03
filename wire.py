import json

def send(f, obj):
    f.write((json.dumps(obj) + '\n').encode())
    f.flush()

def receive(f):
    line = f.readline(65537)
    if not line:
        raise EOFError()
    if len(line) > 65536 or not line.endswith(b'\n'):
        raise ValueError('Invalid frame')
    return json.loads(line)
