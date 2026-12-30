# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging
from nicegui import ui
from .confirm_dialog import ConfirmDialog

LOGGER = logging.getLogger(__name__)

class ChoicesDialog:
    '''
    helper dialog to let the user select an option from a series of choices
    '''
    def __init__(self, choices: list[str], on_confirm: callable[str], on_cancel: callable, on_delete_choice: callable[str] | None = None, label: str = 'Make a selection:'):
        LOGGER.info(f'init choices dialog with {len(choices)} choices')
        self._dialog = ui.dialog().props('persistent id=choices-dialog').classes('pd-dialog choices-dialog')
        self._on_confirm = on_confirm
        self._on_cancel = on_cancel
        self._on_delete = on_delete_choice
        self._choices = choices
        self._chosen = self._choices[0]
        self._label_text = label
        with self._dialog:
            self._column = ui.column().classes('choices-column').props('id=choices-column')

    def _build_dialog(self):
        '''
        build the dialog view
        '''
        LOGGER.debug('building choices dialog')
        self._column.clear()
        def choice_changed(value):
            self._chosen = value.value

        with self._dialog:
            with self._column:
                ui.label(self._label_text).classes('choices-label').props('id=choices-label')
                self._selector = ui.select(options=self._choices, value=self._chosen, clearable=False).classes('param-input choices-select').on_value_change(choice_changed).props('id=choices-selector')
                with ui.row().classes('choices-dialog-row').props('id=choices-btn-row'):
                    if self._on_delete:
                        ui.button(text=None, on_click=self._delete).classes('pd-button delete-button').props('flat id=delete-btn')
                    ui.button(text=None, on_click=self._confirm).classes('pd-button confirm-button').props('flat id=confirm-btn')
                    ui.button(text=None, on_click=self._cancel).classes('pd-button cancel-button').props('flat id=cancel-btn')


    def _confirm(self):
        '''
        handle user confirmation of selection
        '''
        LOGGER.debug('choices dialog confirm')
        try:
            self._on_confirm(self._chosen)
            self._dialog.close()
        except Exception as e:
            ui.notification(e, color='red', close_button=True)

    
    def _cancel(self):
        '''
        handle user canceling selection
        '''
        LOGGER.debug('choices dialog cancel')
        try:
            self._on_cancel()
            self._dialog.close()
        except Exception as e:
            ui.notification(e, color='red', close_button=True)

    def _delete(self):
        '''
        handle user deleting selection
        '''
        LOGGER.debug('choices dialog delete')
        def on_yes():
            self._on_delete(self._chosen)
            new_set = [c for c in self._choices if c != self._chosen]
            new_choice = new_set[0]
            self._selector.set_options(new_set, value=new_choice)
            self._choices = new_set
            self._chosen = new_choice
            self._build_dialog()
        def on_no():
            pass

        conf_dia = ConfirmDialog(f'confirm deleting config {self._chosen}:', on_yes=on_yes, on_no=on_no)
        conf_dia.open()

    def open(self):
        '''
        open the choices dialog
        '''
        LOGGER.debug('openning choices dialog')
        self._build_dialog()
        self._dialog.open()
