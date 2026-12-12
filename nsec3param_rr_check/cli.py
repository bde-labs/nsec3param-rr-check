import os
import sys


def tokens_for(line):
    tokens = []
    token = ''
    for char in line:
        if char in ' \t':
            if token:
                tokens.append(token)
                token = ''
        else:
            token += char
    if token:
        tokens.append(token)
    return tokens


def number(token, width, maximum):
    if not token or len(token) > width:
        return None
    for char in token:
        if char not in '0123456789':
            return None
    value = int(token)
    if value > maximum:
        return None
    return value


def check_bytes(data):
    if len(data) > 2048:
        return 1, 'error too-large\n'
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        return 1, 'error bad-encoding\n'
    if '\0' in text:
        return 1, 'error bad-encoding\n'
    if text.endswith('\r\n'):
        text = text[:-2]
    elif text.endswith('\n') or text.endswith('\r'):
        text = text[:-1]
    if '\r' in text or '\n' in text:
        return 1, 'error extra-line\n'
    tokens = tokens_for(text)
    if tokens:
        first = tokens[0]
        letters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
        if any(char in letters for char in first) and all(char in letters + '0123456789' for char in first):
            if first.lower() != 'nsec3param':
                return 1, 'error bad-type\n'
            tokens = tokens[1:]
    if len(tokens) > 4 or '(' in text or ')' in text:
        return 1, 'error bad-shape\n'
    values = []
    for index, (width, maximum, error) in enumerate(((3, 255, 'bad-hash-alg'), (3, 255, 'bad-flags'), (5, 65535, 'bad-iterations'))):
        value = number(tokens[index] if index < len(tokens) else '', width, maximum)
        if value is None:
            return 1, 'error ' + error + '\n'
        values.append(value)
    salt = tokens[3] if len(tokens) > 3 else ''
    if salt == '-':
        octets = 0
    elif not salt or len(salt) > 510 or len(salt) % 2 or any(char not in '0123456789abcdefABCDEF' for char in salt):
        return 1, 'error bad-salt\n'
    else:
        octets = len(salt) // 2
    algorithm, flags, iterations = values
    output = 'hash-algorithm: {}\nflags: {}\niterations: {}\nsalt-octets: {}\n'.format(algorithm, flags, iterations, octets)
    errors = []
    if algorithm == 0:
        errors.append('reserved-hash')
    elif algorithm != 1:
        errors.append('unknown-hash')
    if flags:
        errors.append('flags-not-zero')
    if iterations:
        errors.append('extra-iterations')
    for error in errors:
        output += 'error ' + error + '\n'
    if octets:
        output += 'warning salt-present\n'
    return (1 if errors else 0), output


def main(args=None):
    if args is None:
        args = sys.argv[1:]
    if len(args) == 1 and args[0] in ('--help', '-h'):
        sys.stdout.write('usage: nsec3param-rr-check <file>\n')
        return 0
    if len(args) != 1 or not args[0] or args[0].startswith('-') or any(c in args[0] for c in '\r\n\0'):
        sys.stderr.write('nsec3param-rr-check: usage error\n')
        return 2
    try:
        fd = os.open(args[0], os.O_RDONLY)
        try:
            data = os.read(fd, 2049)
        finally:
            os.close(fd)
    except OSError:
        sys.stderr.write('nsec3param-rr-check: unreadable\n')
        return 2
    status, output = check_bytes(data)
    sys.stdout.write(output)
    return status


if __name__ == '__main__':
    sys.exit(main())
