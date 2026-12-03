import socket
import sys
import time
import math
from wire import send, receive

name = sys.argv[1] if len(sys.argv) > 1 else '1'
with socket.create_connection(('127.0.0.1', 5050)) as s, s.makefile('rwb') as f:
    while True:
        send(f, {'op': 'GET'})
        reply = receive(f)
        if reply['status'] == 'EMPTY':
            time.sleep(0.5)
            continue
        if reply['status'] != 'TASK':
            break
        job = reply['job']
        data = job['data']
        print(name, 'START', job, flush=True)
        time.sleep(1)
        amount = data.get('amount')
        valid = type(amount) in (int, float) and math.isfinite(amount) and amount > 0
        op = 'ACK' if valid else 'NACK'
        print(name, op, job['id'], data['order_id'], flush=True)
        send(f, {'op': op, 'id': job['id']})
        if receive(f)['status'] != 'OK':
            break
