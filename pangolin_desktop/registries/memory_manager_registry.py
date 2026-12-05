# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import inspect
from ..core.interfaces.component_registry import ComponentRegistry
from pangolin_agent import SimpleMemoryManager, SQLiteMemoryManager

class MemoryManagerRegistry(ComponentRegistry):
    def __init__(self, load_pa_built_ins: bool = True):
        self._memory_manager_registry = {}
        if load_pa_built_ins:
            self.register_manager('sqlite', SQLiteMemoryManager)
            self.register_manager('ephemeral', SimpleMemoryManager)

    @property
    def available_managers(self):
        return [k for k in self._memory_manager_registry.keys()]

    def register_manager(self, name, manager):
        init_sig = inspect.signature(manager.__init__)
        init_params = []

        for param_name, param in init_sig.parameters.items():
            if param_name == 'self':
                continue
            default = (
                param.default if param.default is not inspect.Parameter.empty else None
            )
            init_params.append((param_name, default, param.annotation))

        self._memory_manager_registry[name] = {'constructor': manager, 'constructor_params': init_params}

    def get_manager_constructor_params(self, name):
        if name in self._memory_manager_registry.keys():
            return self._memory_manager_registry[name]['constructor_params']
        return []

    def get_manager(self, name: str, *args):
        return self._memory_manager_registry[name]['constructor'](*args)
