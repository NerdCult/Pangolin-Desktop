# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import re, logging
from nicegui import ui
from nicegui.events import ValueChangeEventArguments
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_app_core.core.types.config import Config

from pangolin_desktop.utils.config_helper import ConfigHelper
from pangolin_desktop.views.confirm_dialog import ConfirmDialog
from .inform_dialog import InformDialog
from .add_key_dialog import AddKeyDialog
from ..utils.help_str import HELP_STR

LOGGER = logging.getLogger(__name__)

class ApiSettingsForm():
    def __init__(self, app_manager: PangolinManager, config_helper : ConfigHelper, config: Config, load_config: callable, rebuild: callable):
        self._app_manager = app_manager
        self._config_helper = config_helper
        self._load_config = load_config
        self._config = config
        self._available_configs = [name for name in self._config_helper.get_config_names() if name != '_default' and name !='_last_used']
    
        with ui.column().classes('settings-column api-settings-column').props('id=settings-column'):   
            self._spinner = ui.spinner(type='hourglass', color='blue', size='10em').classes('busy-spinner').props('id=model-fetching-spinner')
            self._spinner.set_visibility(False)         
    #### session name ####
            self._session_name_temp = self._config.name

            def temp_change(value):
                self._session_name_temp = value
                
            def name_changed():
                val = self._session_name_temp
                cleaned = re.sub(r'[^a-zA-Z0-9 _-]', '', val)
                LOGGER.debug(f'new session name {val} (cleaned: {cleaned})')
                if cleaned != val:
                    ui.notification('Invalid characters removed', close_button=True)
                    val = cleaned
                if val in self._config_helper.get_config_names():
                    LOGGER.debug(f'loading config {val}')
                    self._load_config(self._config_helper.read_config(val))
                else:
                    LOGGER.debug(f'config {val} does not exist yet just setting current name')
                    if val not in self._available_configs:
                        self._available_configs.append(val)
                        self._session_select.set_options(self._available_configs)
                    self._config.name = val
                    if self._session_select.value != val:
                        self._session_select.set_value(val)

            def value_changed(e):
                temp_change(e.sender.value)
                name_changed()

            self._session_select = ui.select(label='session name', options=self._available_configs, value=self._config.name, with_input=True, new_value_mode='add-unique').classes('param-input').on('input-value', lambda e: temp_change(e.args)).on('blur',  lambda: name_changed()).on_value_change(value_changed)

            #self._name_input = ui.input(label='session name', value=self._config.name).classes('param-input session-name-input').on('keydown.enter', lambda e: name_changed(e)).on('blur',  lambda e: name_changed(e)).props('id=name-input')

            with ui.row():
                inform_dialog = InformDialog(HELP_STR)
                ui.button(text=None, on_click=inform_dialog.open).props('flat id=session-inform-btn').classes('pd-button session-inform-btn')

                def save():
                    def on_yes():
                        self._config_helper.save_config(self._config, self._config.name)
                        ui.notification(f'{self._config.name} saved successfully', close_button=True)
                    def on_no():
                        pass
                    if self._config.name in self._config_helper.get_config_names():
                        confirm_dialog = ConfirmDialog(f'{self._config.name} already exists. Overwrite?', on_yes, on_no)
                        confirm_dialog.open()
                    else:
                        on_yes()

                ui.button(text='save', on_click=save).props('flat id=session-save-btn').classes('pd-button  session-save-btn')

                def confirm_delete():
                    def on_yes():
                        if self._config.name in self._config_helper.get_config_names():
                            self._config_helper.delete_config(self._config.name)
                        if self._config.name in self._available_configs:
                            self._available_configs.remove(self._config.name)
                        self._session_select.set_options(self._available_configs)
                        ui.notification(f'{self._config.name} deleted')
                        if len(self._available_configs) > 0:
                            load_config(self._config_helper.read_config(self._available_configs[0]))
                        else:
                            load_config(self._config_helper.read_config(''))
                    def on_no(): 
                        pass
                    confirm_dialog = ConfirmDialog(f'confirm delete {self._config.name}', on_yes=on_yes, on_no=on_no)
                    confirm_dialog.open()

                ui.button(text='delete', on_click=confirm_delete).props('flat id=session-delete-btn').classes('pd-button session-delete-btn')

                def save_as_default():
                    self._config_helper.save_config(self._config, '_default')
                    self._config_helper.save_config(self._config, self._config.name)
                    ui.notification(f'{self._config.name} saved as _default', close_button=True)

                ui.button(text='save as default', on_click=save_as_default).props('flat id=session-default-btn').classes('pd-button' 'session-default-btn')

    #### api ####
            def api_changed(value):
                self._config.api = value.value
                rebuild()

            if self._config.api not in self._app_manager.available_apis():
                first = self._app_manager.available_apis()[0]
                ui.notification(f'{self._config.api} not in available apis selecting {first}', close_button=True)
                self._config.api = first
            
            ui.select(options=self._app_manager.available_apis(), label='API', value= self._config.api, clearable=False).classes('param-input api-select').on_value_change(api_changed).props('id=api-select')

            if not self._config.api or self._config.api == '':
                return

    #### url ####
            def url_changed(value):
                self._config.url = value.sender.value
                rebuild()

            if 'url' in [name for name, _ in self._app_manager.runtime_factory_args(self._config.api)]:
                ui.input(label='url', value=self._config.url).classes('param-input url-input').on('keydown.enter', lambda e: url_changed(e)).on('blur',  lambda e: url_changed(e)).props('id=url-input')

    #### api key ####
            def key_changed(value):
                self._config.key =  value.value
                rebuild()

            if not self._config.key in self._app_manager.available_keys():
                first = self._app_manager.available_keys()[0]
                ui.notification(f'{self._config.key} not in available keys selecting {first}', close_button=True)
                self._config.key = first

            ui.select(options=self._app_manager.available_keys(), label='key', value= self._config.key, clearable=False).classes('param-input key-select').on_value_change(key_changed).props('id=key-select')

            add_key_dialog = AddKeyDialog()
            ui.button(text=None, on_click=add_key_dialog.open).props('flat id=add-key-btn').classes('pd-button add-key-btn')

    #### models ####
            def model_changed(value):
                self._config.model = value.value

            self._model_select = ui.select(options=[], label='model', clearable=False).classes('param-input model-select').on_value_change(model_changed).props('id=model-select')

            async def update_models():
                available_models = self._app_manager.available_models(self._config.api, self._config.url, self._config.key)
                if available_models:
                    ui.timer(0, lambda: self._model_select.set_visibility(True), once=True)
                    if self._config.model not in available_models:
                        first = available_models[0]
                        ui.notification(f'{self._config.model} not in available models selecting {first}', close_button=True)
                        self._config.model = first
                    self._model_select.set_options(available_models)
                    if self._config.model not in available_models:
                        self._config.model = available_models[0]
                    self._model_select.set_value(self._config.model)
                else:
                    self._config.model = ''
                    ui.notification('unable to fetch models', close_button=True)
                    ui.timer(0, lambda: self._model_select.set_visibility(False), once=True)
                ui.timer(0, lambda: self._spinner.set_visibility(False), once=True)

            def show_spinner_and_notify():
                self._spinner.set_visibility(True)
                ui.notification('fetching available models from API', close_button=True)

            ui.timer(0, show_spinner_and_notify, once=True)
            ui.timer(1, update_models, once=True)

    #### system prompt ####
            def system_prompt_changed(value):
                self._config.system_prompt = value.sender.value
            
            ui.textarea(label='system prompt', value=self._config.system_prompt).classes('param-input system-prompt-input').on('keydown.enter', lambda e: system_prompt_changed(e)).on('blur',  lambda e: system_prompt_changed(e)).props('id=system-prompt-input')

    #### max tokens ####
            def max_tokens_changed(value):
                self._config.max_tokens = value.sender.value                 
            
            ui.input(label='max tokens (client side for submission)', value=self._config.max_tokens).classes('param-input max-tokens-input').on('keydown.enter', lambda e: max_tokens_changed(e)).on('blur',  lambda e: max_tokens_changed(e)).props('id=max-tokens-input')

    #### max rounds ####
            def max_rounds_changed(value):
                self._config.max_rounds = value.sender.value                 
            
            ui.input(label='max rounds (agent loop cycles per single user input)', value=self._config.max_rounds).classes('param-input max-rounds-input').on('keydown.enter', lambda e: max_rounds_changed(e)).on('blur',  lambda e: max_rounds_changed(e)).props('id=max-rounds-input')

    #### api kwargs ####
            def api_kwargs_changed(value):
                self._config.api_kwargs = value.sender.value
            
            ui.textarea(label='api kwargs (value will be evaluated as a python dict using ast.literal_eval)', value=self._config.api_kwargs).classes('param-input api-kwargs-input',).on('keydown.enter', lambda e: api_kwargs_changed(e)).on('blur',  lambda e: api_kwargs_changed(e)).props('id=api-kwargs-input')