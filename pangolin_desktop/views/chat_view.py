# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from typing import Any
from nicegui import ui
import asyncio
from ..core.interfaces.desktop_view import DesktopView
from ..core.interfaces.desktop_config import DesktopConfig
from pangolin_agent.messages import AgentMessage
from .settings_view import SettingsView


BUTTON_STYLE = 'whitespace-nowrap'

class ChatView(DesktopView):
    """Minimal stub implementation of DesktopView."""

    def __init__(self, config: DesktopConfig, dark_mode: bool = True) -> None:
        ui.dark_mode(dark_mode)
        ui.add_body_html('''
            <style>
            pre code {
                white-space: pre-wrap !important;
            }
            </style>
            <script>
            document.addEventListener('keydown', (e) => {
                if (e.ctrlKey && e.key === 'Enter') {
                    const btn = document.getElementById("send-btn");
                    if (btn) btn.click();
                }
            });
            </script>
            ''')

        self.settings_dialog = SettingsView(config, self._reload_chat)
        with ui.column().classes("w-full h-[95vh] min-h-0 text-white"):
            with ui.row().classes("w-full shrink-0 items-center gap-2 mt-2"):
                self.settings_button = ui.button("⚙️", on_click=self.settings_dialog.open).classes(BUTTON_STYLE)

            # Chat area - expands to fill remaining space
            self.chat_column = ui.column().classes("flex-grow overflow-y-auto gap-2 w-full min-h-0 chat-scroll-container")

            # Input row - stays at bottom, doesn't shrink
            with ui.row().classes("w-full shrink-0 items-center gap-2 mt-2 h-auto min-h-0"):
                self.input_box = ui.textarea(placeholder="Type your message (send with ctrl+enter or the send button)").props('autogrow input-style="max-height: 100px"').classes('grow resize-none overflow-y-auto')
                self.send_btn = ui.button('send', on_click=self._on_send).classes(BUTTON_STYLE)
                self.send_btn.props('id=send-btn')
                self.stop_btn = ui.button('stop', on_click=self._on_stop, color="red").classes(BUTTON_STYLE)

        self._send_handler: Any = None
        self._interrupt_cb: Any = None
        self.current_behavior: str = ''
        self.current_markdown = None
        self.current_content = ''
        self._accordian = None
        self.auto_collapse_accordian = True
        self.auto_scroll = True
        self.show_thinking = True
        self.show_tool_calls = True
        self.config = config
        self.config.set_view(self)
        self._queue = asyncio.Queue()

        def poll():
            temp_msg: AgentMessage | None = None
            try:
                while True:
                    msg: AgentMessage = self._queue.get_nowait()
                    if msg is None:
                        if temp_msg:
                            self.add_message(temp_msg)
                        return False
                    if temp_msg is None:
                        temp_msg = msg
                    elif msg.behavior == temp_msg.behavior:
                        temp_msg.content += msg.content
                    else:
                        self.add_message(temp_msg)
                        temp_msg = msg

                return False
            except asyncio.QueueEmpty:                
                self.add_message(temp_msg)
                return False
            
        ui.timer(0.1, poll)

        self.settings_dialog.open()

    def _reload_chat(self):
        self.chat_column.clear()
        history = self.config.get_chat_history()
        with self.chat_column:
            for cr in history:
               if cr.role == 'assistant' and cr.content:
                   for part in cr.content:
                       if part.type == 'text':
                           ui.markdown(part.data['text']).classes('self-start bg-emerald-900 break-words text-white p-2 rounded-lg max-w-[80%]  ')

               if cr.tool_calls:
                   for tc in cr.tool_calls:
                       ui.expansion('tool call')
                       ui.markdown(f'``` {str(tc)} ```').classes('self-start bg-yellow-900 text-white p-2 rounded-lg max-w-[80%]')

               if cr.role == 'user' and cr.content:
                   for part in cr.content:
                       if part.type == 'text':
                           ui.markdown(part.data['text']).classes('self-end bg-blue-600 break-words text-white p-2 rounded-lg max-w-[80%]')
            ui.timer(0, self._scroll_to_bottom, once=True)

    def _reset_current(self):
        self.current_content = ''
        self.current_behavior = ''
        self.current_markdown = None

    def _scroll_to_bottom(self):
        if self.auto_scroll:
            ui.run_javascript("document.querySelector('.chat-scroll-container').scrollTop = document.querySelector('.chat-scroll-container').scrollHeight")

    def _on_send(self):
        if self._send_handler:
            self._reset_current()
            user_input = self.input_box.value

            if user_input == '':
                return
            
            self.input_box.value = ''

            with self.chat_column:
                ui.markdown(user_input).classes('self-end bg-blue-600 break-words text-white p-2 rounded-lg max-w-[80%]')
                self._scroll_to_bottom()
            
            self._send_handler(user_input, self._queue)

    def _on_stop(self):
        if self._interrupt_cb:
            self._interrupt_cb()

    def set_on_send(self, handler: callable):
        self._send_handler = handler

    def set_on_interrupt(self, handler: callable):
        self._interrupt_cb = handler

    def add_message(self, message: AgentMessage) -> None:
        if message is None:
            return
        if message.behavior == 'tool_calls':
            if not self.show_tool_calls:
                return
            if self.current_behavior != 'tool_calls':
                if self._accordian:
                    if self.auto_collapse_accordian:
                        self._accordian.close()
                    self._accordian = None
                self.current_behavior = 'tool_calls'
                with self.chat_column:
                    self._accordian = ui.expansion('tool call')
                    self._accordian.open()
                    with self._accordian:
                        self.current_markdown = ui.markdown('').classes('self-start bg-yellow-900 text-white p-2 rounded-lg max-w-[80%]')
                        self.current_content = ''

        if message.behavior == 'thinking':
            if not self.show_thinking:
                return
            if self.current_behavior != 'thinking':
                if self._accordian:
                    if self.auto_collapse_accordian:
                        self._accordian.close()
                    self._accordian = None
                self.current_behavior = 'thinking'
                with self.chat_column:
                    self._accordian = ui.expansion('thinking')
                    self._accordian.open()
                    with self._accordian:
                        self.current_markdown = ui.markdown('').classes('self-start bg-gray-700 break-words text-white p-2 rounded-lg max-w-[80%]')
                        self.current_content = ''

        if message.behavior == 'replying' and self.current_behavior != 'replying':
            if self._accordian:
                if self.auto_collapse_accordian:
                    self._accordian.close()
                self._accordian = None
            self.current_behavior = 'replying'
            with self.chat_column:
                self.current_markdown = ui.markdown('').classes('self-start bg-emerald-900 break-words text-white p-2 rounded-lg max-w-[80%]')
                self.current_content = ''

        if message.behavior == 'error':
            if self.current_behavior != 'error':
                self.current_behavior = 'error'
                with self.chat_column:
                    self.current_markdown = ui.markdown('').classes('self-start bg-red-900 text-white p-2 rounded-lg max-w-[80%]')
                    self.current_content = ''

        if message.behavior == 'done':
            return

        self.current_content += message.content
        self.current_markdown.set_content(self.current_content if self.current_behavior != 'tool_calls' else f"``` {self.current_content} ```")     
        self._scroll_to_bottom()

