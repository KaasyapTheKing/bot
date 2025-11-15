import json
import os

def load_json(path, default):
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except Exception:
        return default

def save_json(path, data):
    temp = path + '.tmp'
    with open(temp, 'w') as f:
        json.dump(data, f, indent=4)
    os.replace(temp, path)
