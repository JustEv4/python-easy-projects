import json

def load_config(path):
    f = open(path)                                   # BUG 1: file never closed
    return json.load(f)


def merge_configs(base, override):
    for key in override:
        base[key] = override[key]                    # BUG 2: mutates caller's dict
    return base


def get_setting(config, key, default=None):
    value = config.get(key)
    if value is None:                                # BUG 3: explicit None value treated as missing
        return default
    return value


def parse_numbers(text):
    result = []
    for token in text.split(","):
        result.append(int(token))                    # BUG 4: ValueError on "" or " 3 "
    return result


def read_all_lines(path):
    lines = []
    for line in open(path):                          # BUG 5: leak + no encoding
        lines.append(line.strip())
    return lines


def save_report(data, path):
    with open(path, "w") as f:
        f.write(str(data))                           # BUG 6: not JSON, reload will fail
