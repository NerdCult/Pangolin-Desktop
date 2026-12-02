# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from ..core.interfaces.desktop_config import DesktopConfig
from ..core.interfaces.agent_controller import AgentController
from ..core.interfaces.component_controller import ComponentController
from pangolin_agent.messages import ChatRecord
from pangolin_agent.core.exceptions import PangolinValueError, PangolinTypeError
from pangolin_agent.core.interfaces import MemoryManager, SkillManager, Toolbox, Guardrail, RAGComponent
import asyncio, json, ast
from threading import Event
from pathlib import Path
from uuid import UUID

class PangolinConfig(DesktopConfig):
    def __init__(self, agent_controller: AgentController, memory_controller: ComponentController, skills_controller: ComponentController, toolbox_controller: ComponentController):
        self._save_path = Path.cwd().joinpath(f'sessions')
        self._save_path.mkdir(parents=True, exist_ok=True)
        self.view = None
        self._controller = agent_controller
        self._memory_controller = memory_controller
        self._skills_controller = skills_controller
        self._toolbox_controller = toolbox_controller
        self._session_name = ''
        self._session_id = ''
        self._current_api = ''
        self._available_models = []
        self._url = ''
        self._key = ''
        self._model = ''
        self._system_prompt = ''
        self._memory_manager_name = ''
        self._memory_params = {}
        self._memory_manager: MemoryManager | None = None
        self._skills_manager_name = 'None'
        self._skills_params = {}
        self._toolbox_name = 'None'
        self._toolbox_params = {}
        self._guardrail_name = 'None'
        self._guardrail_params = []
        self._rag_connection = ''
        self._max_tokens = 32_000
        self._max_rounds = 10
        self._api_kwargs = '{}'

        if Path(self._save_path).joinpath('last_used.json').exists():
            self.load_config(Path(self._save_path).joinpath('last_used.json'))

    @property
    def current_api(self) -> str:
        if self._current_api == '':
            self._current_api = self.available_apis[0]
        return self._current_api

    @current_api.setter
    def current_api(self, value: str) -> None:
        if not value:
            raise ValueError('model name cannot be empty')
        self._current_api = value
        self._try_make_provider()

    @property
    def available_apis(self):
        if self._controller is None:
            return []
        return self._controller.available_apis

    @property
    def url(self):
        return self._url

    @url.setter
    def url(self, value: str):
        self._url = value
        self._try_make_provider()

    @property
    def model(self):
        if self._model == '':
            self._model = self._available_models[0]
        return self._model

    @model.setter
    def model(self, value: str):
        self._model = value

    @property
    def key(self):
        return self._key

    @key.setter
    def key(self, value: str):
        self._key = value
        self._try_make_provider()

    @property
    def current_runtime_factory_args(self):
        try:
            return self._controller.get_factory_args(self._current_api)
        except KeyError:
            return []

    @property
    def available_models(self):
        return self._available_models

    @property
    def system_prompt(self):
        return self._system_prompt

    @system_prompt.setter
    def system_prompt(self, value: str):
        self._system_prompt = value

    @property
    def max_tokens(self):
        return self._max_tokens

    @max_tokens.setter
    def max_tokens(self, value):
        self._max_tokens = value

    @property
    def max_rounds(self):
        return self._max_rounds

    @max_rounds.setter
    def max_rounds(self, value):
        self._max_rounds = value

    @property
    def api_kwargs(self):
        return self._api_kwargs

    @api_kwargs.setter
    def api_kwargs(self, value):
        self._api_kwargs = value

#### MEMORY ####

    @property
    def available_memory_managers(self):
        return self._memory_controller.available_managers

    @property
    def memory_manager(self):
        if self._memory_manager_name == '':
            self._memory_manager_name = self.available_memory_managers[0]
        return self._memory_manager_name

    @memory_manager.setter
    def memory_manager(self, value: str):
        self._memory_manager_name = value
    
    @property
    def memory_params(self):
        return self._memory_params

    @memory_params.setter
    def memory_params(self, value: dict):
        self._memory_params = value

    @property
    def selected_memory_init_args(self):
        return self._memory_controller.get_manager_constructor_params(self._memory_manager_name)

    #### SKILLS ####

    @property
    def available_skills_managers(self):
        return self._skills_controller.available_managers

    @property
    def skills_manager(self):
        if self._skills_manager_name == '':
            self._skills_manager_name = self.available_skills_managers[0]
        return self._skills_manager_name

    @skills_manager.setter
    def skills_manager(self, value: str):
        self._skills_manager_name = value
    
    @property
    def skills_params(self):
        return self._skills_params

    @skills_params.setter
    def skills_params(self, value: dict):
        self._skills_params = value

    @property
    def selected_skills_init_args(self):
        return self._skills_controller.get_manager_constructor_params(self._skills_manager_name)

    #### TOOLBOX ####

    @property
    def available_toolbox_managers(self):
        return self._toolbox_controller.available_managers

    @property
    def toolbox(self):
        if self._toolbox_name == '':
            self._toolbox_name = self.available_toolbox_managers[0]
        return self._toolbox_name

    @toolbox.setter
    def toolbox(self, value: str):
        self._toolbox_name = value
    
    @property
    def toolbox_params(self):
        return self._toolbox_params

    @toolbox_params.setter
    def toolbox_params(self, value: dict):
        self._toolbox_params = value

    @property
    def selected_toolbox_init_args(self):
        return self._toolbox_controller.get_manager_constructor_params(self._toolbox_name)
    
    def _try_make_provider(self):
        if self._current_api == '' or self._controller is None:
            return
        args = []
        for name, default in self._controller.get_provider_args(self._current_api):
            if name == 'url' or name == 'base_url':
                if self._url == '':
                    return
                args.append(self._url)
            if name == 'key' or name == 'api_key':
                if self._key == '':
                    return
                args.append(self._key)
                
        p =  self._controller.get_provider( self._current_api, *args)
        if p:
            self._available_models = p.list_models()
        else:
            self._available_models.clear()
        
    def make_runtime(self):
        args = []
        memory = None
        for name, default in self._controller.get_factory_args(self._current_api):
            if name == 'url' or name == 'base_url':
                args.append(self._url)
            if name == 'model' or name == 'model_name':
                args.append(self._model)
            if name == 'key' or name == 'api_key':
                args.append(self._key)
            if name == 'system_prompt':
                args.append(self._system_prompt)

            if name == 'memory_manager' or name == 'memory':
                mem_args = []
                for name, default, ann in self.selected_memory_init_args:
                    if name == 'self':
                        continue
                    mem_args.append(self._convert_param_type(name, default, ann, self._memory_params))
                memory = self._memory_controller.get_manager(self._memory_manager_name, *mem_args)
                if not isinstance(memory, MemoryManager):
                    raise PangolinTypeError('memory manager does not implement pangolin_agent.core.interfaces.MemoryManager')
                self._memory_manager = memory
                args.append(memory)

            if name == 'skill_manager' or name == 'skills' or name == 'skills_manager':
                if self._skills_manager_name == 'None':
                    args.append(None)
                    continue
                skills_args = []
                for name, default, ann in self.selected_skills_init_args:
                    if name == 'self':
                        continue
                    skills_args.append(self._convert_param_type(name, default, ann, self._skills_params))
                skills = self._skills_controller.get_manager(self._skills_manager_name, *skills_args)
                if not isinstance(skills, SkillManager):
                    raise PangolinTypeError('skill manager does not implement pangoin_agent.core.interfaces.SkillManager')
                args.append(skills)

            if name == 'toolbox' or name == 'tools' or name == 'toolbox_manager':
                if self._toolbox_name == 'None':
                    args.append(None)
                    continue
                tbox_args = []
                for name, default, ann in self.selected_toolbox_init_args:
                    if name == 'self':
                        continue
                    tbox_args.append(self._convert_param_type(name, default, ann, self._toolbox_params))
                args.append(self._toolbox_controller.get_manager(self._toolbox_name, *tbox_args))

            if name == 'guardrail':
                args.append(None)
            if name == 'rag_connection' or name == 'rag_component':
                args.append(None)
            if name == 'max_tokens':
                args.append(int(self._max_tokens))
            if name == 'max_rounds':
                args.append(int(self._max_rounds))    

        api_kwargs = {}

        if name == 'api_kwargs':
            if self._api_kwargs != '':
                api_kwargs = ast.literal_eval(self._api_kwargs)
                if not isinstance(api_kwargs, dict):
                    raise PangolinValueError('api_kwargs must be a python dict {"param", value}')

        self._controller.make_runtime(self.current_api, *args, **api_kwargs)
        self.save_config('last_used')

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

    def get_chat_history(self):
        return self._memory_manager.get_history()

    def set_view(self, view):
        self.view = view
        self.wire_view_to_controller()

    def wire_view_to_controller(self):
        if self.view and self._controller:
            stop: Event = Event()
            done: Event = Event()

            def on_send(record: ChatRecord, queue: asyncio.Queue):
                 stop.clear()
                 done.clear()
                 _ = asyncio.create_task(self._controller.handle_user_message_to_queue(record, queue, stop, done))

            def on_interupt():
                stop.set()

            self.view.set_on_interrupt(on_interupt)
            self.view.set_on_send(on_send)

    def save_config(self, name: str):
        config = {            
        'current_api': self._current_api,
        'url': self._url,
        'key': self._key,
        'model': self._model,
        'system_prompt': self._system_prompt,
        'memory_manager': self._memory_manager_name,
        'memory_params': self._memory_params,
        'skills_manager': self._skills_manager_name,
        'skills_params': self._skills_params,
        'toolbox': self._toolbox_name,
        'toolbox_params': self._toolbox_params,
        # self._guardrail = None
        # self._rag_connection = None
        'max_tokens':  self._max_tokens,
        'max_rounds': self._max_rounds,
        'api_kwargs': self._api_kwargs
        }

        with open(self._save_path.joinpath(f'{name}.json'), mode='w') as config_file:
            config_file.write(json.dumps(config))

    def load_config(self, path):
        with open(path, mode='r') as config_file:
            config = json.loads(config_file.read())
            self.current_api = config['current_api'] if 'current_api' in config else self.available_apis[0]
            self.url = config['url'] if 'url' in config else ''
            self.key = config['key'] if 'key' in config else ''
            self.model = config['model'] if 'model' in config else ''
            self.system_prompt = config['system_prompt'] if 'system_prompt' in config else ''
            self.memory_manager = config['memory_manager'] if 'memory_manager' in config else self.available_memory_managers[0]
            self.memory_params = config['memory_params'] if 'memory_params' in config else {}
            self.skills_manager = config['skills_manager'] if 'skills_manager' in config else self.available_skills_managers[0]
            self.skills_params = config['skills_params'] if 'skills_params' in config else {}
            self.toolbox = config['toolbox'] if 'toolbox' in config else self.available_toolbox_managers[0]
            self.toolbox_params = config['toolbox_params'] if 'toolbox_params' in config else {}

            self.max_tokens = config['max_tokens'] if 'max_tokens' in config else self._max_tokens
            self.max_rounds = config['max_rounds'] if 'max_rounds' in config else self._max_rounds
            self.api_kwargs = config['api_kwargs'] if 'api_kwargs' in config else self._api_kwargs