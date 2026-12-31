# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import json
from pathlib import Path
from pangolin_app_core.core.interfaces.key_registry import KeyRegistry

class KeyHelper:
    def __init__(self, key_registry : KeyRegistry):
        self._key_registry = key_registry
        self._key_file = Path.cwd().joinpath('keys.json')
        self._keys = {}
        self.reload_keys()

    def reload_keys(self):
        if self._key_file.exists():
            with open(self._key_file) as f:
                key_str = f.read()
                self._keys = json.loads(key_str)
        for name in self._keys:
            key = self.get_key(name)
            self._key_registry.register_key(name, key['type'], key['value'] )

    def get_key(self, name):
        return self._keys[name]

    def save_key(self, name, type, value):
        self._keys[name] = {'type': type, 'value': value}
        self._save_keys()

    def _save_keys(self):
        with open(self._key_file, 'w') as f:
            f.write(json.dumps(self._keys))
        self.reload_keys()

    def get_key_names(self):
        return [name for name in self._keys.keys()]

    def remove_key(self, name: str):
        self._keys.pop(name)
        self._key_registry.remove_key(name)
        self._save_keys()

