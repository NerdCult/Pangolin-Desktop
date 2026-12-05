# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import os
from typing import Literal
from pathlib import Path
from pangolin_agent.core.exceptions import PangolinValueError
from ..core.interfaces.key_registry import KeyRegistry

key_types = Literal['env_var', 'file', 'string']

class PangolinKeyRegistry(KeyRegistry):
    def __init__(self):
        self._registry = {}
        self.register_key('no key', 'string', 'no_key')

    @property
    def available_keys(self):
        return [k for k in self._registry.keys()]

    def register_key(self, name: str, key_type: key_types, getter_value: str):
        self._registry[name] = (key_type, getter_value)
    
    def get_key(self, name):
        k = self._registry[name]
        if k[0] == 'env_var':
            try:
                return os.getenv(k[1])
            except Exception as e:
                raise PangolinValueError(e)
            
        if k[0] == 'file':
            file = Path(k[1])
            if file.exists():
                with open(file=file, mode='r')as f:
                    return f.read()
            raise PangolinValueError(f'key file {k[1]} does not exist')

        if k[0] == 'string':
            return k[1]

            