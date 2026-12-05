# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import inspect
from ..core.interfaces.component_registry import ComponentRegistry
from pangolin_agent import SimpleSkillManager, AdvancedSkillManager, RAGSkillManager

class SkillManagerRegistry(ComponentRegistry):
    def __init__(self, load_pa_built_ins: bool = True):
        self._skills_manager_registry = {}
        def dummy():
            return None
        self._skills_manager_registry['None'] = {'constructor': dummy, 'constructor_params': []}
        if load_pa_built_ins:
            self.register_manager('simple', SimpleSkillManager)
            self.register_manager('advanced', AdvancedSkillManager)
            self.register_manager('rag', RAGSkillManager)

    @property
    def available_managers(self):
        return [k for k in self._skills_manager_registry.keys()]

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

        self._skills_manager_registry[name] = {'constructor': manager, 'constructor_params': init_params}

    def get_manager_constructor_params(self, name):
        if name in self._skills_manager_registry.keys():
            return self._skills_manager_registry[name]['constructor_params']
        return []

    def get_manager(self, name: str, *args):
        return self._skills_manager_registry[name]['constructor'](*args)
