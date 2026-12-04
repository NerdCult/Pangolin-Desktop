# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from ..core.interfaces.app_manager import AppManager
from ..core.interfaces.agent_controller import AgentController
from ..core.interfaces.component_controller import ComponentController
from ..core.types.config import Config
from ..controllers import PangolinAgentController, MemoryManagerController, SkillManagerController, ToolboxController
from pangolin_agent.core.exceptions import PangolinValueError, PangolinTypeError
from pangolin_agent.core.interfaces import MemoryManager, SkillManager
import ast
from uuid import UUID

class PangolinManager(AppManager):
    def __init__(
            self, 
            agent_controller: AgentController = PangolinAgentController(), 
            memory_controller: ComponentController = MemoryManagerController(), 
            skills_controller: ComponentController = SkillManagerController(), 
            toolbox_controller: ComponentController = ToolboxController()
            ):
        self.view = None
        self._controller = agent_controller
        self._memory_controller = memory_controller
        self._skills_controller = skills_controller
        self._toolbox_controller = toolbox_controller

    def available_apis(self):
        if self._controller is None:
            return []
        return self._controller.available_apis

    def runtime_factory_args(self, api_name):
        try:
            return self._controller.get_factory_args(api_name)
        except KeyError:
            return []

    def available_models(self, api_name, url='', key=''):
        if (api_name == ''): return []
        return self._try_get_models(api_name, url, key)

#### MEMORY ####

    def available_memory_managers(self):
        return self._memory_controller.available_managers

    def memory_init_args(self, memory_manager_name):
        return self._memory_controller.get_manager_constructor_params(memory_manager_name)

    #### SKILLS ####

    def available_skills_managers(self):
        return self._skills_controller.available_managers

    def skills_init_args(self, skill_manager_name):
        return self._skills_controller.get_manager_constructor_params(skill_manager_name)

    #### TOOLBOX ####

    def available_toolbox_managers(self):
        return self._toolbox_controller.available_managers

    def toolbox_init_args(self, toolbox_name):
        return self._toolbox_controller.get_manager_constructor_params(toolbox_name)
    
    def _try_get_models(self, api_name, url='', key=''):
        args = []
        for name, _ in self._controller.get_provider_args(api_name):
            if name == 'url' or name == 'base_url':
                if url == '':
                    return
                args.append(url)
            if name == 'key' or name == 'api_key':
                if key == '':
                    return
                args.append(key)
                
        p =  self._controller.get_provider(api_name, *args)
        if p:
            return p.list_models()
        else:
            return []
        
    def make_runtime(self, config: Config):
        args = []
        for name, default in self._controller.get_factory_args(config.api):
            if name == 'url' or name == 'base_url':
                args.append(config.url)
            if name == 'model' or name == 'model_name':
                args.append(config.model)
            if name == 'key' or name == 'api_key':
                args.append(config.key)
            if name == 'system_prompt':
                args.append(config.system_prompt)

            if name == 'memory_manager' or name == 'memory':
                mem_args = []
                for name, default, ann in self.memory_init_args(config.memory_manager_name):
                    if name == 'self':
                        continue
                    mem_args.append(self._convert_param_type(name, default, ann, config.memory_manager_args))
                memory = self._memory_controller.get_manager(config.memory_manager_name, *mem_args)
                if not isinstance(memory, MemoryManager):
                    raise PangolinTypeError('memory manager does not implement pangolin_agent.core.interfaces.MemoryManager')
                args.append(memory)

            if name == 'skill_manager' or name == 'skills' or name == 'skills_manager':
                if config.skill_manager_name == 'None':
                    args.append(None)
                    continue
                skills_args = []
                for name, default, ann in self.skills_init_args(config.skill_manager_name):
                    if name == 'self':
                        continue
                    skills_args.append(self._convert_param_type(name, default, ann, config.skill_manager_args))
                skills = self._skills_controller.get_manager(config.skill_manager_name, *skills_args)
                if not isinstance(skills, SkillManager):
                    raise PangolinTypeError('skill manager does not implement pangoin_agent.core.interfaces.SkillManager')
                args.append(skills)

            if name == 'toolbox' or name == 'tools' or name == 'toolbox_manager':
                if config.toolbox_name == 'None':
                    args.append(None)
                    continue
                tbox_args = []
                for name, default, ann in self.toolbox_init_args(config.toolbox_name):
                    if name == 'self':
                        continue
                    tbox_args.append(self._convert_param_type(name, default, ann, config.toolbox_args))
                args.append(self._toolbox_controller.get_manager(config.toolbox_name, *tbox_args))

            if name == 'guardrail':
                args.append(None)
            if name == 'rag_connection' or name == 'rag_component':
                args.append(None)
            if name == 'max_tokens':
                args.append(int(config.max_tokens))
            if name == 'max_rounds':
                args.append(int(config.max_rounds))    

        api_kwargs = {}

        if name == 'api_kwargs':
            if config.api_kwargs != '':
                api_kwargs = ast.literal_eval(config.api_kwargs)
                if not isinstance(api_kwargs, dict):
                    raise PangolinValueError('api_kwargs must be a python dict {"param", value}')

        return self._controller.make_runtime(config.api, *args, **api_kwargs)

    def _convert_param_type(self, name, default, ann, params):
        if name in params.keys():
            type_str = str(ann)
            param_value = params[name]
            try:
                if param_value == '' and 'None' in type_str:
                    return None
                if 'uuid' in type_str:
                    return UUID(param_value)
                if 'int' in type_str:
                    return int(param_value)
                if 'float' in type_str:
                    return float(param_value)
                if 'bool' in type_str:
                    return bool(param_value)
                if param_value == '':
                    raise PangolinValueError(f'parameter {name} is a required value')
                return param_value
            except Exception as e:
                raise PangolinValueError(f'parameter {name} could not be correctly parsed as the type {type_str}')
        else:
            return default
