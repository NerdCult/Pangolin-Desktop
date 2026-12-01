# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from ..core.interfaces.desktop_config import DesktopConfig

class ApiSettingsForm():
    def __init__(self, config: DesktopConfig, rebuild: callable):
        self.config = config
        self.current_factory_args_names = [name for name, _ in self.config.current_runtime_factory_args]
    
        with ui.column().classes('w-full gap-2'):
            def api_changed(value):
                self.config.current_api = value.value
                rebuild()
            ui.select(options=self.config.available_apis, label='API', value= self.config.current_api, clearable=False).classes('w-full').on_value_change(api_changed)

            if not self.config.current_api:
                return

            def url_changed(value):
                 self.config.url = value.sender.value
                 rebuild()

            if 'url' in self.current_factory_args_names:
                ui.input(label='url', value=self.config.url).classes('w-full').on('keydown.enter', lambda e: url_changed(e)).on('blur',  lambda e: url_changed(e))

            def key_changed(value):
                 self.config.key =  value.sender.value
                 rebuild()

            ui.input(label='key', value=self.config.key).classes('w-full').on('keydown.enter', lambda e: key_changed(e)).on('blur', lambda e: key_changed(e))

            def model_changed(value):
                 self.config.model = value.value

            if self.config.available_models:
                ui.select(options=self.config.available_models, label='model', value= self.config.model, clearable=False).classes('w-full').on_value_change(model_changed)

            def system_prompt_changed(value):
                             self.config.system_prompt = value.sender.value
            
            ui.textarea(label='system prompt', value=self.config.system_prompt).classes('w-full').on('keydown.enter', lambda e: system_prompt_changed(e)).on('blur',  lambda e: system_prompt_changed(e))

            def max_tokens_changed(value):
                 self.config.max_tokens = value.sender.value                 
            
            ui.input(label='max tokens (client side for submission)', value=self.config.max_tokens).classes('w-full').on('keydown.enter', lambda e: max_tokens_changed(e)).on('blur',  lambda e: max_tokens_changed(e))

            def max_rounds_changed(value):
                 self.config.max_rounds = value.sender.value                 
            
            ui.input(label='max rounds (agent loop cycles per single user input)', value=self.config.max_rounds).classes('w-full').on('keydown.enter', lambda e: max_rounds_changed(e)).on('blur',  lambda e: max_rounds_changed(e))

            
            def api_kwargs_changed(value):
                             self.config.api_kwargs = value.sender.value
            
            ui.textarea(label='api kwargs (value will be evaluated as a python dict using ast.literal_eval)', value=self.config.api_kwargs).classes('w-full').on('keydown.enter', lambda e: api_kwargs_changed(e)).on('blur',  lambda e: api_kwargs_changed(e))