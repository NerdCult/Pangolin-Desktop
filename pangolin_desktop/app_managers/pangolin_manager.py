# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from ..core.interfaces.app_manager import AppManager
from ..core.interfaces.runtime_registry import RuntimeRegistry
from ..core.interfaces.component_registry import ComponentRegistry
from ..core.interfaces.key_registry import KeyRegistry
from ..core.types.config import Config
from ..registries import PangolinRuntimeRegistry, MemoryManagerRegistry, SkillManagerRegistry, ToolboxRegistry, PangolinKeyRegistry, GuardrailRegistry
from pangolin_agent.core.exceptions import PangolinValueError, PangolinTypeError
from pangolin_agent.core.interfaces import MemoryManager, SkillManager, Toolbox, RAGComponent
from pangolin_agent import RAGRouter
import ast
from uuid import UUID

class PangolinManager(AppManager):
    def __init__(
            self, 
            runtime_registry: RuntimeRegistry = PangolinRuntimeRegistry(), 
            memory_registry: ComponentRegistry = MemoryManagerRegistry(), 
            skills_registry: ComponentRegistry = SkillManagerRegistry(), 
            toolbox_registry: ComponentRegistry = ToolboxRegistry(),
            key_registry: KeyRegistry = PangolinKeyRegistry(),
            guardrail_registry: GuardrailRegistry = GuardrailRegistry()
            ):
        self.view = None
        self.runtime_registry = runtime_registry
        self.memory_registry = memory_registry
        self.skills_registry = skills_registry
        self.toolbox_registry = toolbox_registry
        self.key_registry = key_registry
        self.guardrail_registry = guardrail_registry

    #### api/models ####

    def available_apis(self):
        if self.runtime_registry is None:
            return []
        return self.runtime_registry.available_apis
    
    def _try_get_models(self, api_name, url='', key=''):
        args = []
        for name, _ in self.runtime_registry.get_provider_args(api_name):
            if name == 'url' or name == 'base_url':
                if url == '':
                    return
                args.append(url)
            if name == 'key' or name == 'api_key':
                if key == '':
                    return
                args.append(self.key_registry.get_key(key))
                
        p =  self.runtime_registry.get_provider(api_name, *args)
        if p:
            return p.list_models()
        else:
            return []

    def available_models(self, api_name, url='', key=''):
        if (api_name == ''): return []
        return self._try_get_models(api_name, url, key)

#### MEMORY ####

    def available_memory_managers(self):
        return self.memory_registry.available_managers

    def memory_init_args(self, memory_manager_name):
        return self.memory_registry.get_manager_constructor_params(memory_manager_name)

    #### SKILLS ####

    def available_skills_managers(self):
        return self.skills_registry.available_managers

    def skills_init_args(self, skill_manager_name):
        return self.skills_registry.get_manager_constructor_params(skill_manager_name)

    #### TOOLBOX ####

    def available_toolboxes(self):
        return self.toolbox_registry.available_managers

    def toolbox_init_args(self, toolbox_name):
        return self.toolbox_registry.get_manager_constructor_params(toolbox_name)

    #### GUARDRAIL ####

    def available_guardrails(self):
        return self.guardrail_registry.available_managers

    def guardrail_init_args(self, guardrail_name):
        return self.guardrail_registry.get_manager_constructor_params(guardrail_name)
    
    #### keys ####
    def available_keys(self):
        return self.key_registry.available_keys

    #### make runtime ####

    def runtime_factory_args(self, api_name):
        try:
            return self.runtime_registry.get_factory_args(api_name)
        except KeyError:
            return []

    def _convert_param_type(self, name, default, ann, params):
        if name in params.keys():
            type_str = str(ann)
            param_value = params[name]
            try:
                if param_value == '' and 'None' in type_str:
                    return None
                if 'list' in type_str:
                    if isinstance(param_value, list):
                        return param_value
                    return param_value.split(',')
                    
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
                print (f'{name} {param_value} {type_str}')
                raise PangolinValueError(f'parameter {name} could not be correctly parsed as the type {type_str}')
        else:
            return default

    def make_runtime(self, config: Config):
        args = []
        skills = None
        tools = None
        for name, default in self.runtime_registry.get_factory_args(config.api):
            if name == 'url' or name == 'base_url':
                args.append(config.url)
            if name == 'model' or name == 'model_name':
                args.append(config.model)
            if name == 'key' or name == 'api_key':
                args.append(self.key_registry.get_key(config.key))
            if name == 'system_prompt':
                args.append(config.system_prompt)

            if name == 'memory_manager' or name == 'memory':
                mem_args = []
                for name, default, ann in self.memory_init_args(config.memory_manager_name):
                    if name == 'self':
                        continue
                    mem_args.append(self._convert_param_type(name, default, ann, config.memory_manager_args))
                memory = self.memory_registry.get_manager(config.memory_manager_name, *mem_args)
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
                skills = self.skills_registry.get_manager(config.skill_manager_name, *skills_args)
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
                tools = self.toolbox_registry.get_manager(config.toolbox_name, *tbox_args)
                if not isinstance(tools, Toolbox):
                    raise PangolinTypeError('toolbox does not implement pangoin_agent.core.interfaces.Toolbox')
                args.append(tools)

            if name == 'guardrail':
                if config.guardrail_name == 'None':
                    args.append(None)
                    continue
                gr_args = []
                for name, default, ann in self.guardrail_init_args(config.guardrail_name):
                    if name == 'self':
                        continue
                    gr_args.append(self._convert_param_type(name, default, ann, config.guardrail_args))
                args.append(self.guardrail_registry.get_manager(config.guardrail_name, *gr_args))

            if name == 'rag_connection' or name == 'rag_component':
                rag = RAGRouter(
                    skill_manager= skills if skills and isinstance(skills, RAGComponent) else None,
                    toolbox=tools if tools and isinstance(tools, RAGComponent) else None)
                args.append(rag)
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

        return self.runtime_registry.make_runtime(config.api, *args, **api_kwargs)
