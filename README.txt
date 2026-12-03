Python 3.10+, стандартная библиотека.
В отдельных терминалах из папки проекта:
python broker.py
python worker.py 1
python worker.py 2
python producer.py
python producer.py --stats
Ожидаемый итог: completed=8, failed=2, queued=0, active=0.
Ctrl+C останавливает процессы. Остановка worker до ACK возвращает задачу в очередь, если лимит попыток не исчерпан. Данные в памяти; реальные платежи не выполняются. STATS считает задачи, а не уникальные заказы. Повторная обработка возможна.
