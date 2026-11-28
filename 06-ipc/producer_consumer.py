import mmap
import multiprocessing
import os
import struct
import tempfile
import time

BUFFER_SIZE = 1024
FLAG_POSITION = 0
LENGTH_POSITION = 1
DATA_POSITION = 5
MESSAGES = [
    'привет из процесса-производителя',
    'вторая строка через общую память',
    'последнее сообщение',
]


def shared_directory():
    if os.path.isdir('/dev/shm'):
        return '/dev/shm'
    return tempfile.gettempdir()


def open_buffer(path):
    file = open(path, 'r+b')
    return mmap.mmap(file.fileno(), BUFFER_SIZE), file


def producer(path, messages):
    buffer, file = open_buffer(path)
    for message in messages:
        while buffer[FLAG_POSITION] != 0:
            time.sleep(0.01)
        data = message.encode('utf-8')
        buffer[LENGTH_POSITION:LENGTH_POSITION + 4] = struct.pack('!I', len(data))
        buffer[DATA_POSITION:DATA_POSITION + len(data)] = data
        buffer[FLAG_POSITION] = 1
        print(f'производитель отправил: {message}', flush=True)
    buffer.close()
    file.close()


def consumer(path, count):
    buffer, file = open_buffer(path)
    for _ in range(count):
        while buffer[FLAG_POSITION] == 0:
            time.sleep(0.01)
        length = struct.unpack('!I', buffer[LENGTH_POSITION:LENGTH_POSITION + 4])[0]
        data = bytes(buffer[DATA_POSITION:DATA_POSITION + length])
        buffer[FLAG_POSITION] = 0
        print(f'потребитель получил: {data.decode("utf-8")}', flush=True)
    buffer.close()
    file.close()


def main():
    descriptor, path = tempfile.mkstemp(dir=shared_directory(), prefix='ipc_', suffix='.bin')
    os.close(descriptor)
    with open(path, 'wb') as file:
        file.write(b'\0' * BUFFER_SIZE)

    receiver = multiprocessing.Process(target=consumer, args=(path, len(MESSAGES)))
    sender = multiprocessing.Process(target=producer, args=(path, MESSAGES))

    receiver.start()
    sender.start()

    sender.join()
    receiver.join()

    os.unlink(path)
    print(f'буфер {path} удалён')


if __name__ == '__main__':
    main()
