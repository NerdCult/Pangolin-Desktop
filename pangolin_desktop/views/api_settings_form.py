# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import re
from nicegui import ui
from ..core.interfaces.app_manager import AppManager
from ..core.types.config import Config

class ApiSettingsForm():
    def __init__(self, app_manager: AppManager, config: Config, rebuild: callable):
        self._app_manager = app_manager
        self._config = config
        self.current_factory_args_names = [name for name, _ in self._app_manager.runtime_factory_args(self._config.api)]
    
        with ui.column().classes('w-full gap-2'):            
    #### session name ####
            def name_changed(value):
                 val = value.sender.value
                 cleaned = re.sub(r'[^a-zA-Z0-9 _-]', '', val)
                 if cleaned != val:
                      val = cleaned
                      ui.notification('Invalid characters removed')
                      self._name_input.value = val

                 self._config.name = val

            self._name_input = ui.input(label='session name', value=self._config.name).classes('w-full').on('keydown.enter', lambda e: name_changed(e)).on('blur',  lambda e: name_changed(e))

    #### api ####
            def api_changed(value):
                self._config.api = value.value
                rebuild()

            if self._config.api not in self._app_manager.available_apis():
                first = self._app_manager.available_apis()[0]
                ui.notification(f'{self._config.api} not in available apis selecting {first}')
                self._config.api = first
            
            ui.select(options=self._app_manager.available_apis(), label='API', value= self._config.api, clearable=False).classes('w-full').on_value_change(api_changed)

            if not self._config.api or self._config.api == '':
                return

    #### url ####
            def url_changed(value):
                 self._config.url = value.sender.value
                 rebuild()

            if 'url' in self.current_factory_args_names:
                ui.input(label='url', value=self._config.url).classes('w-full').on('keydown.enter', lambda e: url_changed(e)).on('blur',  lambda e: url_changed(e))

    #### api key ####
            def key_changed(value):
                 self._config.key =  value.value
                 rebuild()

            if not self._config.key in self._app_manager.available_keys():
                first = self._app_manager.available_keys()[0]
                ui.notification(f'{self._config.key} not in available keys selecting {first}')
                self._config.key = first

            ui.select(options=self._app_manager.available_keys(), label='key', value= self._config.key, clearable=False).classes('w-full').on_value_change(key_changed)

    #### models ####
            def model_changed(value):
                 self._config.model = value.value

            available_models = self._app_manager.available_models(self._config.api, self._config.url, self._config.key)
            if available_models:
                if self._config.model not in available_models:
                    first = available_models[0]
                    ui.notification(f'{self._config.model} not in available models selecting {first}')
                    self._config.model = first

                ui.select(options=self._app_manager.available_models(self._config.api, self._config.url, self._config.key), label='model', value= self._config.model,   clearable=False).classes('w-full').on_value_change(model_changed)

    #### system prompt ####
            def system_prompt_changed(value):
                self._config.system_prompt = value.sender.value
            
            ui.textarea(label='system prompt', value=self._config.system_prompt).classes('w-full').on('keydown.enter', lambda e: system_prompt_changed(e)).on('blur',  lambda e: system_prompt_changed(e))

    #### max tokens ####
            def max_tokens_changed(value):
                 self._config.max_tokens = value.sender.value                 
            
            ui.input(label='max tokens (client side for submission)', value=self._config.max_tokens).classes('w-full').on('keydown.enter', lambda e: max_tokens_changed(e)).on('blur',  lambda e: max_tokens_changed(e))

    #### max rounds ####
            def max_rounds_changed(value):
                 self._config.max_rounds = value.sender.value                 
            
            ui.input(label='max rounds (agent loop cycles per single user input)', value=self._config.max_rounds).classes('w-full').on('keydown.enter', lambda e: max_rounds_changed(e)).on('blur',  lambda e: max_rounds_changed(e))

    #### api kwargs ####
            def api_kwargs_changed(value):
                             self._config.api_kwargs = value.sender.value
            
            ui.textarea(label='api kwargs (value will be evaluated as a python dict using ast.literal_eval)', value=self._config.api_kwargs).classes('w-full').on('keydown.enter', lambda e: api_kwargs_changed(e)).on('blur',  lambda e: api_kwargs_changed(e))