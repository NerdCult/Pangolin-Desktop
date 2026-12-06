# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from .confirm_dialog import ConfirmDialog

class ChoicesDialog:
    '''
    helper dialog to let the user select an option from a series of choices
    '''
    def __init__(self, choices: list[str], on_confirm: callable[str], on_cancel: callable, on_delete_choice: callable[str] | None = None, label: str = 'Make a selection:'):
        self._dialog = ui.dialog().props('persistent').style('background:#2d3748;color:#f9fafb;border-radius:0.5rem')
        self._on_confirm = on_confirm
        self._on_cancel = on_cancel
        self._on_delete = on_delete_choice
        self._choices = choices
        self._chosen = self._choices[0]
        self._label_text = label
        with self._dialog:
            self._column = ui.column()

    def _build_dialog(self):
        self._column.clear()
        def choice_changed(value):
            self._chosen = value.value

        with self._dialog:
            with self._column:
                ui.label(self._label_text)
                self._selector = ui.select(options=self._choices, value=self._chosen, clearable=False).classes('w-full').on_value_change(choice_changed)
                with ui.row().classes("w-full shrink-0 items-center gap-2 mt-2 h-auto min-h-0"):
                    if self._on_delete:
                        ui.button(text='delete', color='red', on_click=self._delete)
                    ui.button(text='confirm', on_click=self._confirm)
                    ui.button(text='cancel', on_click=self._cancel)


    def _confirm(self):
        try:
            self._on_confirm(self._chosen)
            self._dialog.close()
        except Exception as e:
            ui.notification(e, color='red')

    
    def _cancel(self):
        try:
            self._on_cancel()
            self._dialog.close()
        except Exception as e:
            ui.notification(e, color='red')

    def _delete(self):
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
        self._build_dialog()
        self._dialog.open()
