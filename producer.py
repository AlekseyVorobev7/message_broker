import socket
import sys
from wire import send, receive

with socket.create_connection(('127.0.0.1', 5050)) as s, s.makefile('rwb') as f:
    if '--stats' not in sys.argv:
        for i in range(1, 11):
            amount = -100 if i in (4, 8) else i * 100
            send(f, {'op': 'PUT', 'data': {'order_id': i, 'amount': amount}})
            print(receive(f))
    send(f, {'op': 'STATS'})
    print(receive(f))
