import socketserver
from queue import Queue, Empty
from uuid import uuid4
from threading import Lock
from wire import send, receive

jobs = Queue()
failed = Queue()
lock = Lock()
completed = 0
active = 0

def retry(job):
    job['attempts'] += 1
    if job['attempts'] >= 3:
        failed.put(job)
        print('DLQ', job, flush=True)
    else:
        jobs.put(job)

class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        global completed, active
        pending = None
        try:
            while True:
                req = receive(self.rfile)
                op = req.get('op')
                out = {'status': 'OK'}
                with lock:
                    if op == 'PUT':
                        job = {'id': uuid4().hex, 'data': req['data'], 'attempts': 0}
                        jobs.put(job)
                        out['id'] = job['id']
                    elif op == 'GET' and pending is None:
                        try:
                            pending = jobs.get_nowait()
                            active += 1
                            out = {'status': 'TASK', 'job': pending}
                        except Empty:
                            out = {'status': 'EMPTY'}
                    elif op in ('ACK', 'NACK') and pending and req.get('id') == pending['id']:
                        if op == 'NACK':
                            retry(pending)
                        else:
                            completed += 1
                        jobs.task_done()
                        pending = None
                        active -= 1
                    elif op == 'STATS':
                        out.update(queued=jobs.qsize(), active=active, completed=completed, failed=failed.qsize())
                    else:
                        out = {'status': 'ERROR'}
                send(self.wfile, out)
        except (EOFError, OSError, ValueError, KeyError, AttributeError):
            pass
        finally:
            if pending is not None:
                with lock:
                    retry(pending)
                    jobs.task_done()
                    active -= 1

class Broker(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

if __name__ == '__main__':
    with Broker(('127.0.0.1', 5050), Handler) as server:
        print('Broker ready', flush=True)
        server.serve_forever()
