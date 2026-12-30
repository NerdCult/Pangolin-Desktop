# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging, json
from typing import get_args
from nicegui import ui
from pathlib import Path
from pangolin_app_core.registries.pangolin_key_registry import key_types

LOGGER = logging.getLogger(__name__)


class AddKeyDialog:
    def __init__(self, on_close: callable | None = None):
        self._key_file_path = Path.cwd().joinpath('keys.json')
        LOGGER.info(f'using key file path {self._key_file_path}')
        self._keys = {}
        self._on_close = on_close
        self._key_types = list(get_args(key_types))
        self._dialog = ui.dialog().props('persistent id=add-key-dialog').classes('pd-dialog add-key-dialog')
        with self._dialog:
            with ui.column().classes('add-key-column').props('id=add-key-column'):
                with ui.row().classes('add-key-dialog-row').props('id=saved-key-btn-row'):
                    self._available_keys_spinner = ui.select(label='saved keys', options=[]).classes('param-input')
                    self._delete_key_btn = ui.button(text='delete').props('flat')
                self._name_input = ui.input(label='key name').classes('param-input')
                self._type_spinner = ui.select(label='key type', options=self._key_types, value=self._key_types[0]).classes('param-input')
                self._value_input = ui.input(label='value').classes('param-input')
                with ui.row().classes('add-key-dialog-row').props('id=add-key-btn-row'):
                    ui.button(text=None, on_click=self._save).classes('pd-button add-key-save-btn').props('flat id=add-key-save-btn')
                    ui.button(text=None, on_click=self._close).classes('pd-button add-key-close-btn').props('flat id=add-key-close-btn')

    def _load_keys(self):
        if self._key_file_path.exists():
            with open(self._key_file_path) as f:
                keys_str = f.read()
                self._keys = json.loads(keys_str)
                LOGGER.info(f'{len(self._keys)} keys loaded')
                if len(self._keys) > 0:
                    self._available_keys_spinner.set_options([name for name in self._keys])
                    self._available_keys_spinner.set_value(self._available_keys_spinner.options[0])

    def open(self):
        self._load_keys()
        self._dialog.open()

    def _close(self):
        self._dialog.close()

    def _save(self):
        key = {'name': self._name_input.value, 'type':self._type_spinner.value, 'value': self._value_input.value}
        self._name_input.value = ''
        self._type_spinner.value = self._key_types[0]
        self._value_input.value = ''
        self._keys[key['name']] = {'type':self._type_spinner.value, 'value': self._value_input.value}
        keys_json = json.dumps(self._keys)
        LOGGER.info(f'saving key {key['name']} to {keys_json}')
        with open(self._key_file_path, mode='w') as f:
            f.write(keys_json)
        self._load_keys()
            