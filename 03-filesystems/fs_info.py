import os
import stat
import time

HOME = os.path.expanduser('~')
TARGETS = [path for path in [HOME, '/tmp', '/dev/shm'] if os.path.isdir(path)]


def unescape_mount(value):
    return value.replace('\\040', ' ').replace('\\011', '\t').replace('\\012', '\n')


def filesystem_type(path):
    path = os.path.abspath(path)
    best_mount = ''
    best_type = ''
    try:
        mounts = open('/proc/mounts', encoding='utf-8')
    except OSError:
        return 'неизвестно'

    with mounts as file:
        for line in file:
            parts = line.split()
            if len(parts) < 3:
                continue
            mount_point = unescape_mount(parts[1])
            if path == mount_point or path.startswith(mount_point.rstrip('/') + '/'):
                if len(mount_point) >= len(best_mount):
                    best_mount = mount_point
                    best_type = parts[2]
    return best_type


def human(size):
    units = ['Б', 'КБ', 'МБ', 'ГБ', 'ТБ']
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f'{value:.1f} {unit}'
        value /= 1024


def filesystem_info(path):
    stats = os.statvfs(path)
    block_size = stats.f_frsize
    total = stats.f_blocks * block_size
    free = stats.f_bfree * block_size
    available = stats.f_bavail * block_size
    used = total - free

    return {
        'путь': path,
        'тип': filesystem_type(path),
        'размер блока': f'{block_size} Б',
        'всего блоков': f'{stats.f_blocks}',
        'свободных блоков': f'{stats.f_bfree}',
        'доступно блоков': f'{stats.f_bavail}',
        'объём': human(total),
        'занято': human(used),
        'свободно': human(free),
        'inode всего': f'{stats.f_files}',
        'inode свободно': f'{stats.f_ffree}',
        'максимум имени': f'{stats.f_namemax}',
    }


def file_type(mode):
    if stat.S_ISREG(mode):
        return 'обычный файл'
    if stat.S_ISDIR(mode):
        return 'каталог'
    if stat.S_ISLNK(mode):
        return 'символическая ссылка'
    if stat.S_ISCHR(mode):
        return 'символьное устройство'
    if stat.S_ISBLK(mode):
        return 'блочное устройство'
    if stat.S_ISFIFO(mode):
        return 'FIFO'
    if stat.S_ISSOCK(mode):
        return 'сокет'
    return 'неизвестно'


def file_info(path):
    stats = os.stat(path)
    return {
        'путь': path,
        'inode': f'{stats.st_ino}',
        'тип': file_type(stats.st_mode),
        'права': stat.filemode(stats.st_mode),
        'права (oct)': oct(stat.S_IMODE(stats.st_mode)),
        'ссылок': f'{stats.st_nlink}',
        'владелец': f'uid {stats.st_uid}, gid {stats.st_gid}',
        'размер': f'{stats.st_size} Б',
        'блоков': f'{stats.st_blocks}',
        'размер блока': f'{stats.st_blksize} Б',
        'изменён': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stats.st_mtime)),
        'открыт': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stats.st_atime)),
        'создан/изменён inode': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stats.st_ctime)),
    }


def print_table(title, data):
    print(title)
    width = max(len(key) for key in data)
    for key, value in data.items():
        print(f'  {key:<{width}}  {value}')
    print()


def main():
    print('Информация о файловых системах')
    print('=' * 40)
    for target in TARGETS:
        print_table(f'Файловая система: {target}', filesystem_info(target))

    print('Информация о файлах')
    print('=' * 40)
    sample_paths = []
    for directory in [HOME, '/dev/shm']:
        path = os.path.join(directory, 'fs_sample.txt')
        with open(path, 'w', encoding='utf-8') as file:
            file.write('пример файла для проверки stat\n')
        sample_paths.append(path)

    for path in sample_paths:
        print_table(f'Файл: {path}', file_info(path))
        os.unlink(path)

    print_table('Скрипт', file_info(__file__))


if __name__ == '__main__':
    main()
