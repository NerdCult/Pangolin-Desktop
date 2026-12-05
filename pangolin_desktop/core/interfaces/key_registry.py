# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from typing import Protocol

class KeyRegistry(Protocol):    
    def register_key(self, name, key_type: str, getter_value: str):...

    @property
    def available_keys(self) -> list[str]:...

    def get_key(self, name: str) -> str:...