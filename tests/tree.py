import os
import sys


def entry_action(entry):
    if entry.is_symlink():
        return 'fail'
    if entry.name == '.git' and entry.is_dir(follow_symlinks=False):
        return 'skip'
    if entry.name == '__pycache__':
        return 'fail'
    return 'visit'


def walk(path):
    with os.scandir(path) as entries:
        for entry in entries:
            action = entry_action(entry)
            if action == 'fail':
                return False
            if action == 'skip':
                continue
            if entry.is_dir(follow_symlinks=False):
                if not walk(entry.path):
                    return False
            elif entry.is_file(follow_symlinks=False):
                with open(entry.path, 'rb') as source:
                    data = source.read()
                if b'\0' in data:
                    return False
                try:
                    data.decode('utf-8')
                except UnicodeDecodeError:
                    return False
            else:
                return False
    return True


if __name__ == '__main__':
    if not walk('.'):
        sys.stderr.write('project tree validation failed\n')
        sys.exit(1)
