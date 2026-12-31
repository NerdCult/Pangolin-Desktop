# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging, json, re
from typing import get_args
from nicegui import ui
from pangolin_app_core.core.interfaces.key_registry import KeyRegistry
from pangolin_app_core.registries.pangolin_key_registry import key_types

from pangolin_desktop.utils.key_helper import KeyHelper

LOGGER = logging.getLogger(__name__)


class AddKeyDialog:
    def __init__(self, key_registry: KeyRegistry, on_close: callable | None = None):
        self._key_helper = KeyHelper(key_registry)
        self._keys = {}
        self._on_close = on_close
        self._key_types = list(get_args(key_types))
        self._dialog = ui.dialog().props('persistent id=add-key-dialog').classes('pd-dialog add-key-dialog')
        with self._dialog:
            with ui.column().classes('add-key-column').props('id=add-key-column'):
                self._key_name_temp = ''

                def temp_change(value):
                    self._key_name_temp = value

                def name_changed():
                    val = self._key_name_temp
                    cleaned = re.sub(r'[^a-zA-Z0-9 _-]', '', val)
                    LOGGER.debug(f'new key name {val} (cleaned: {cleaned})')
                    if cleaned != val:
                        ui.notification('Invalid characters removed', close_button=True)
                        val = cleaned
                    if val in self._keys:
                        LOGGER.debug(f'loading key {val}')
                        key = self._key_helper.get_key(val)
                        self._type_spinner.set_value(key['type'])
                        self._value_input.set_value(key['value'])
                    else:
                        LOGGER.debug(f'key {val} does not exist yet just setting current name')
                        if val not in self._keys:
                            self._keys.append(val)
                            self._key_select.set_options(self._keys)
                        if self._key_select.value != val:
                            self._key_select.set_value(val)

                def value_changed(e):
                    temp_change(e.sender.value)
                    name_changed()

                self._key_select = ui.select(label='key name', options=self._keys, with_input=True, new_value_mode='add-unique').classes('param-input').on('input-value', lambda e: temp_change(e.args)).on('blur',  lambda: name_changed()).on_value_change(value_changed)

                self._type_spinner = ui.select(label='key type', options=self._key_types, value=self._key_types[0]).classes('param-input')
                self._value_input = ui.input(label='value').classes('param-input')
                with ui.row().classes('add-key-dialog-row').props('id=add-key-btn-row'):
                    ui.button(text=None, on_click=self._save).classes('pd-button add-key-save-btn').props('flat id=add-key-save-btn')
                    ui.button(text=None, on_click=self._delete).classes('pd-button add-key-delete-btn').props('flat id=add-key-delete-btn')
                    ui.button(text=None, on_click=self._close).classes('pd-button add-key-close-btn').props('flat id=add-key-close-btn')
        
        self._load_keys()

    def _load_keys(self):
        self._keys = self._key_helper.get_key_names()
        if len(self._keys) > 0:
            self._key_select.set_options([name for name in self._keys])
            if self._key_select.value not in self._keys:
                self._key_select.set_value(self._keys[0])

    def open(self, current_key: str | None):
        self._load_keys()
        self._dialog.open()
        if current_key and current_key in self._keys:
            self._key_select.set_value(current_key)

    def _close(self):
        self._dialog.close()
        self._on_close()

    def _save(self):
        self._key_helper.save_key(self._key_select.value, self._type_spinner.value, self._value_input.value)
        self._load_keys()

    def _delete(self):
        self._key_helper.remove_key(self._key_select.value)
        self._load_keys()
            