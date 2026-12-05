# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui

class ChoicesDialog:
    def __init__(self, choices: list[str], on_confirm: callable[str], on_cancel: callable):
        self._dialog = ui.dialog().props('persistent').style('background:#2d3748;color:#f9fafb;border-radius:0.5rem')
        self._on_confirm = on_confirm
        self._on_cancel = on_cancel
        self._chosen = choices[0]
        def choice_changed(value):
            self._chosen = value.value

        with self._dialog:
            with ui.column():
                ui.select(options=choices, value=self._chosen, clearable=False).classes('w-full').on_value_change(choice_changed)
                with ui.row().classes("w-full shrink-0 items-center gap-2 mt-2 h-auto min-h-0"):
                    ui.button(text='yes', on_click=self._confirm)
                    ui.button(text='no', on_click=self._cancel)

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

    def open(self):
        self._dialog.open()
