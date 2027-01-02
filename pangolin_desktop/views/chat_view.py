# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from typing import Any
from nicegui import ui, app
from PIL import Image
import io, base64, asyncio, logging, json, shutil
from threading import Event
from pathlib import Path
from datetime import datetime
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_app_core.core.types.config import Config
from pangolin_agent.messages import AgentMessage, ChatRecord
from pangolin_agent.core.interfaces import AgentRuntime, EventHandlerGuardrail
from pangolin_agent.messages import user_record, Part
from .settings_view import SettingsView
from .confirm_dialog import ConfirmDialog
from ..utils.config_helper import ConfigHelper

LOGGER = logging.getLogger(__name__)

class ChatView:

    def __init__(
            self, 
            app_manager: PangolinManager,  
            dark_mode: bool = True) -> None:
        '''
        Attaches a NiceGUI front end to a Pangolin App Core PangolinManager instance
        '''
        # use library background if local background.jpg doesn't exist
        background_path = Path.cwd().joinpath('background.jpg') if Path.cwd().joinpath('background.jpg').exists() else Path(__file__).parent.joinpath('background.jpg')

        self._upload_dir = Path('./uploads')
        Path.mkdir(self._upload_dir, exist_ok=True)
        app.add_static_files('/uploads', './uploads')
        
        ui.query('.nicegui-content').classes('nicegui-reset')
        ui.dark_mode(dark_mode)

        # load the default style
        ui.add_css(Path(__file__).parent.joinpath('style.css'))

        # check for and load local custom styling
        if Path.cwd().joinpath('style.css').exists():
            LOGGER.info(f'loading custom css')
            ui.add_css(Path.cwd().joinpath('style.css'))

        script = ''
        # load default script
        with open(Path(__file__).parent.joinpath('script.js'), encoding='utf-8') as f:
            script = f.read()

        # check for and load local custom script
        if Path.cwd().joinpath('script.js').exists():
            LOGGER.info('loading custom script')
            with open(Path.cwd().joinpath('script.js')) as f:
                script += f.read()

        LOGGER.debug(f'script: \n {script}')
        ui.add_body_html(('''
            <script>\n''' + script + '''\n
            </script>
            '''))

        self._config_helper = ConfigHelper(Path.cwd().joinpath('sessions'))
        self._config: Config | None = None
        self._speech_to_speech = False
        self._msg_to_speak = ''

        with ui.image(background_path).classes('background-image').props('fit=contain id=background-image'):
            LOGGER.debug('creating background and spinner')
            self._main_column = ui.column().classes('main-column').props('id=main-column')
            self._spinner = ui.spinner(type='hourglass', color='blue', size='10em').classes('busy-spinner').props('id=spinner')
            self._spinner.set_visibility(False)
        with self._main_column:
            self._header = ui.row().classes('chat-header-row').props('id=header-row')
            with self._header:
                LOGGER.debug('creating header')
                self.settings_btn = ui.button(None, on_click=self._open_settings).classes('pd-button settings-button').props('flat').props('id=settings-btn')
                self._session_summary_label = ui.label(self._get_session_summary() if self._config else 'session not set').props('id=session-summary-label').classes('summary-label')

            # Chat area - expands to fill remaining space
            self._chat_column = ui.column().classes("chat-column chat-scroll-container").props('id=chat-column')

            # Input row - stays at bottom, doesn't shrink
            LOGGER.debug('creating upload row')
            self._upload_row = ui.row().classes('upload-row').props('id=upload-row').classes('upload-row')
            with self._upload_row:
                async def _on_file_uploaded(event):
                    LOGGER.debug('on file upload called')
                    file_type = event.file.name.split('.')[-1].lower()
                    if file_type in ['jpg', 'jpeg', 'png']:
                        self._current_attachments[event.file.name] = event.file
                        ui.notification(f'{event.file.name} added to attachments', close_button=True)
                        return

                    ui.notification(f'{event.file.name} is an unsupported type', close_button=True)
                def _on_removed(event):
                    LOGGER.debug('file on removed called')
                    for filename in event.args:
                        if filename in self._current_attachments.keys():
                            self._current_attachments.pop(filename)
                            ui.notification(f'{filename} removed from attachments', close_button=True)

                self._file_add = ui.upload(on_upload=_on_file_uploaded, label='pick a file').classes('file-add').props('id=file-add').on('removed', _on_removed, js_handler='(files) => emit(files.map(f => f.name))')

                def on_voice_selected(value):
                    LOGGER.debug(f'voice {value.value} selected')
                    app.storage.user['selected_voice'] = value.value

                self._voice_select = ui.select(options=[], label='Voice').classes('voice-select').props('id=voice-select').on_value_change(on_voice_selected)

            with ui.row().classes('chat-input-row').props('id=chat-input-row'):
                LOGGER.debug('creating input row')
                self._attachment_btn = ui.button(None, on_click=self._toggle_show_upload).classes('attachment-button').props('flat').props('id=attachment-btn')
                async def start_stt():
                    LOGGER.info('starting STT')
                    try:
                        ui.run_javascript('cancelSpeaking()')
                        if self._speech_to_speech:
                            ui.run_javascript('stopStt()')
                            self._speech_to_speech = False
                            self._sts_button.classes(remove='active')
                        else:
                            ui.run_javascript('startStt()')
                            self._speech_to_speech = True
                            self._sts_button.classes(add='active')
                    except Exception as e:
                        LOGGER.error(f'STT failed: {e}')
                        ui.notification(f'STT failed: {e}', close_button=True)

                self._sts_button = ui.button(None, on_click=start_stt).classes('sts-button').props('flat id=sts-btn')
                self.input_box = ui.textarea(placeholder="Type your message (send with ctrl+enter or the send button)").props('autogrow input-style="max-height: 100px"').classes('chat-input-text-area').props('id=input-box')
                self.send_btn = ui.button(None, on_click=self._on_send).classes('pd-button send-button').props('flat').props('id=send-btn')
                self.stop_btn = ui.button(None, on_click=self._on_stop).classes('pd-button stop-button').props('flat').props('id=stop-btn')
                self.stop_btn.set_visibility(False)

        self._toggle_show_upload(False)
        self.settings_dialog = SettingsView(app_manager, self._config_helper, self.load_config)
        self.auto_collapse_accordian = True
        self.auto_scroll = True
        self.show_thinking = True
        self.show_tool_calls = True
        self.max_image_dimensions = 1024
        self._send_handler: Any = None
        self._interrupt_cb: Any = None
        self._current_behavior: str = ''
        self._current_markdown = None
        self._current_content = ''
        self._accordian = None
        self._current_attachments = {}
        self._app_manager: PangolinManager = app_manager
        self._session: AgentRuntime | None = None
        self._queue = asyncio.Queue()
        self._pause_polling = Event()

        self._load_keys()

        def poll():
            ''''
            pull messages off the queue and concate by message type 
            only update the ui on queue empty or message type change
            '''
            if self._pause_polling.is_set():
                return False
            
            temp_msg: AgentMessage | None = None
            try:
                while True and not self._pause_polling.is_set():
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

            except asyncio.QueueEmpty:     
                pass      
            if temp_msg:
                self.add_message(temp_msg)
            return False
            
        ui.timer(0.1, poll) # yield enough delay in timer to make sure the web sockets and other event loop events can keep the app alive

        def check_default():
            if self._load_default_session(): 
                self.settings_dialog.first_run = False
            else:
                self._open_settings()
        ui.timer(0, check_default, once=True) 

    def _open_settings(self):
        '''
        open the settings dialog
        '''
        LOGGER.debug(f'opening settings {self._config.name if self._config else 'no current config'}')
        if self._config:
            ui.timer(0, lambda: self.settings_dialog.load_config(self._config.copy()), once=True)
        ui.timer(0.1, self.settings_dialog.open, once=True)
        
    def _load_keys(self):
        path = Path.cwd().joinpath('keys.json')
        if path.exists():
            with open(path) as f:
                keys_str = f.read()
                keys = json.loads(keys_str)
                LOGGER.info(f'{len(keys)} keys loaded')
                for name, key in keys.items():
                    self._app_manager.key_registry.register_key(name, key['type'], key['value'])

    def _load_default_session(self):
        '''
        Check for an load the 'default' session. return True if found and loaded, False if not found
        '''
        if self._config_helper.config_exists('_default'):
            config = self._config_helper.read_config('_default')
            self.load_config(config)
            return True
        if self._config_helper.config_exists('_last_used'):
            config = self._config_helper.read_config('_last_used')
            self.load_config(config)
            return True
        return False

    def _show_spinner(self, show = True):
        '''
        show the busy spinner
        '''
        LOGGER.debug(f'show spinner {show}')
        def show_spinner():
            with self._main_column:
                self._spinner.set_visibility(show)

        ui.timer(0, show_spinner, once=True)

    def _get_session_summary(self):
        '''
        get a session summart string for display
        '''
        return f'SESSION: {self._config.name}     API: {self._config.api}     MODEL: {self._config.model} '

    def _reload_chat(self):
        '''
        clear the chat column
        fetch and display the chat history from the current session
        '''
        self._chat_column.clear()
        if not self._session:
            return
        history = self._session.memory_manager.get_history()
        LOGGER.info(f'reloading chat with {len(history)} messages')
        with self._chat_column:
            for cr in history:
                if cr.role == 'assistant' and cr.content:
                    for part in cr.content:
                        if part.type == 'text':
                            ui.markdown(part.data['text']).classes('pd-markdown assistant-message')

                if cr.tool_calls:
                    for tc in cr.tool_calls:
                       ui.expansion(text=None).classes('tool-call-accordian')
                       ui.markdown(f'``` {str(tc)} ```').classes('pd-markdown tool-call-message')

                if cr.role == 'user' and cr.content:
                    for part in cr.content:
                        if part.type == 'image_url':
                            def open_big(src: str):
                                with ui.dialog() as dialog, ui.card().classes('user-image-container'):
                                    ui.image(src).classes('user-image')
                                dialog.open()

                            img = ui.image(Path(self._upload_dir).joinpath(part.extra['file_name'])).classes('user-image-thumbnail')
                            img.on('click', lambda s=img.source: open_big(s))
                        if part.type == 'text':
                           ui.label(part.data['text']).classes('pd-markdown user-message')
            ui.timer(1, self._scroll_to_bottom, once=True)

    def _reset_current(self):
        '''
        reset the properties that track the current agent message type to control concating and ui display
        '''
        self._current_content = ''
        self._current_behavior = ''
        self._current_markdown = None

    def _scroll_to_bottom(self):
        '''
        scroll to the bottom of the chat column
        '''
        if self.auto_scroll:
            ui.run_javascript("document.querySelector('.chat-scroll-container').scrollTop = document.querySelector('.chat-scroll-container').scrollHeight")

    def _toggle_show_upload(self, show: bool | None = None):
        '''
        toggle visibility of the attachment row
        '''
        LOGGER.debug(f'toggle show upload {show}')
        if show is not None:
            self._upload_row.set_visibility(show)
            if show:
                self._attachment_btn.classes(add='active')
            else:
                self._attachment_btn.classes(remove='active')
        else:
            if self._upload_row.visible:
                self._attachment_btn.classes(remove='active')
            else:
                self._attachment_btn.classes(add='active')
            self._upload_row.set_visibility(not self._upload_row.visible)

    async def _process_attachments(self):
        '''
        Process the uploaded attachments 
        '''
        if self._current_attachments:
            LOGGER.info(f'processing {len(self._current_attachments.keys())} attachments')
            retval = []
            for name in self._current_attachments.keys():
                try:
                    file = self._current_attachments[name]
                    data = await file.read()
                    image = Image.open(io.BytesIO(data))
                    image.thumbnail((self.max_image_dimensions, self.max_image_dimensions))
                    save_name = f'{Path(name).stem}_{datetime.now().strftime('%Y%m%d%h_%H%M%S')}{Path(name).suffix}'
                    image.save(Path(self._upload_dir).joinpath(save_name), format='PNG')
                    buf = io.BytesIO()
                    image.save(buf, format='PNG')
                    b64 = base64.b64encode(buf.getvalue()).decode('ascii')
                    p = Part(type='image_url', data={'media_type': 'image/png', 'base64': b64}, extra={'file_name': save_name})
                    retval.append(p)
                except Exception as e:
                    LOGGER.error(f'error processing attachment {name}: {e}')
            self._current_attachments.clear()
            self._file_add.reset()
            return retval
        else:
            return []

    async def _on_send(self):
        '''
        check the _send_handler is set
        display the users input
        invoke _send_handler
        '''
        LOGGER.debug('building user input')
        self._on_stop()
        self._reset_current()
        attachment_parts: list[Part] = await self._process_attachments()
        if self._send_handler:
            user_input = self.input_box.value

            if user_input == '':
                return
            
            ui.timer(0, lambda: self.input_box.set_value(''), once=True)

            with self._chat_column:
                for part in attachment_parts:
                    if part.extra and 'file_name' in part.extra.keys():
                        def open_big(src: str):
                            with ui.dialog() as dialog, ui.card().classes('user-image-container'):
                                ui.image(src).classes('user-image')
                            dialog.open()

                        img = ui.image(Path(self._upload_dir).joinpath(part.extra['file_name'])).classes('user-image-thumbnail')
                        img.on('click', lambda s=img.source: open_big(s))
                ui.label(user_input).classes('pd-markdown user-message')
                self._scroll_to_bottom()

            chat_record = user_record(user_input)

            for part in attachment_parts:
                chat_record.content.insert(0, part)
            
            self._toggle_show_upload(False)
            self.stop_btn.set_visibility(True)
            LOGGER.info('sending user message')
            await self._send_handler(chat_record)
            self.stop_btn.set_visibility(False)

    def _on_stop(self):
        '''
        check and invoke the _interrupt_cb to interrupt the agent turn
        '''
        LOGGER.debug('on stop called')
        if self._interrupt_cb:
            self._interrupt_cb()

    def load_config(self, config: Config):
        '''
        accept a config
        create the runtime session
        update the chat
        connect to the session and assign the event handlers
        '''
        LOGGER.info('loading config')
        LOGGER.debug(f'config: \n {config.to_json()}')
        self._show_spinner()
        self._load_keys()
        self._main_loop = asyncio.get_running_loop()
        self._config = config.copy()

        self._session_summary_label.set_text('LOADING')

        async def update():
            LOGGER.info('updating session')
            self._session = await asyncio.to_thread(self._app_manager.make_runtime, self._config.copy())
            self._session_summary_label.set_text(self._get_session_summary())
            if isinstance(self._session.guardrail, EventHandlerGuardrail):
                self._session.guardrail.set_event_handler(self._guardrail_handler)
            self._reload_chat()
            self._wire_session()
            with self._main_column:
                #sometimes voices don't load the first time so try twice
                voices = await ui.run_javascript('window.getVoices()')
                if not voices or len(voices) == 0:
                    voices = await ui.run_javascript('window.getVoices()')
                
                if voices and len(voices) > 0:
                    LOGGER.debug(f'{len(voices)} voices found')
                    self._voice_select.set_options(voices)
                    if 'selected_voice' in app.storage.user:
                        LOGGER.info('previous voice selection found')
                        self._voice_select.set_value(app.storage.user['selected_voice'])
                self._show_spinner(False)
                self.settings_dialog.load_config(config)

        self._main_loop.create_task(update())

    def speak(self, text: str):
        '''
        cleans text and speaks it using the browser built in text to speech
        '''
        LOGGER.info('speak called')
        LOGGER.debug(f'speech text submitted {text}')
        # Escape quotes so the JS string doesn't break
        safe = text.replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"').replace("\n", " ").replace("\r", " ").replace("\t", " ").replace('`', '')
        LOGGER.debug(f'speech text cleaned {safe}')
        voice = ''
        if 'selected_voice' in app.storage.user:
            voice = app.storage.user['selected_voice']
        ui.run_javascript(f'speak("{safe}", "{voice}");')
        for h in LOGGER.handlers:
            h.flush()


    def add_message(self, message: AgentMessage) -> None:
        '''
        append the chat ui with the stream of incoming Agent Messages
        '''
        msg_str = f'adding message {str(message)}'
        LOGGER.debug(msg_str)
        if message is None:
            return
        if message.behavior == 'tool_calls':
            if not self.show_tool_calls:
                return
            if self._current_behavior != 'tool_calls':
                if self._accordian: # collapse the last expansion
                    if self.auto_collapse_accordian:
                        self._accordian.close()
                    self._accordian = None
                self._current_behavior = 'tool_calls'
                with self._chat_column:
                    self._accordian = ui.expansion(text=None).classes('tool-call-accordian') # create collapsable element for the tool calls
                    self._accordian.open()
                    with self._accordian:
                        self._current_markdown = ui.markdown('').classes('pd-markdown tool-call-message')
                        self._current_content = ''

        if message.behavior == 'thinking':
            if not self.show_thinking:
                return
            if self._current_behavior != 'thinking':
                if self._accordian: # collapse the last expansion
                    if self.auto_collapse_accordian:
                        self._accordian.close()
                    self._accordian = None
                self._current_behavior = 'thinking'
                with self._chat_column:
                    self._accordian = ui.expansion(text=None).classes('thinking-accordian') #create a new expansion for thinking output
                    self._accordian.open()
                    with self._accordian:
                        self._current_markdown = ui.markdown('').classes('pd-markdown thinking-message')
                        self._current_content = ''

        if message.behavior == 'replying':            
            if self._speech_to_speech:
                self._msg_to_speak += message.content
            if self._current_behavior != 'replying':
                if self._accordian: # collapse the previous expansion
                    if self.auto_collapse_accordian:
                        self._accordian.close()
                    self._accordian = None
                self._current_behavior = 'replying'
                with self._chat_column:
                    self._current_markdown = ui.markdown('').classes('pd-markdown assistant-message')
                    self._current_content = ''

        if message.behavior == 'error':
            if self._current_behavior != 'error':
                self._current_behavior = 'error'
                with self._chat_column:
                    self._current_markdown = ui.markdown('').classes('pd-markdown error-message')
                    self._current_content = ''

        if message.behavior == 'done':
            if self._speech_to_speech and self._msg_to_speak:
                self.speak(self._msg_to_speak)
                self._msg_to_speak = ''
            return

        self._current_content += message.content
        self._current_markdown.set_content(self._current_content if self._current_behavior != 'tool_calls' else f"``` {self._current_content} ```")     
        self._scroll_to_bottom()

    def _set_on_send(self, handler):
        '''
        set the handler for message send events
        '''
        LOGGER.info('set on send')
        self._send_handler = handler

    def _set_on_stop(self, handler):
        '''
        set the handler for interupt events
        '''
        LOGGER.debug('set on stop')
        self._interrupt_cb = handler

    def _show_gr_dialog(self, event_message: str, on_yes: callable, on_no: callable):
        '''
        show a dialog to allow or deny guardrail events
        '''
        LOGGER.info(f'showing guardrail dialog {event_message}')
        with self._chat_column:
            cd = ConfirmDialog(event_message, on_yes=on_yes, on_no=on_no)
            cd.open()

    def _guardrail_handler(self, event_message: str, on_yes: callable, on_no: callable):
        '''
        Event Handler for EventHandlerGuardrail implementations
        '''
        LOGGER.debug(f'guardrail handler called {event_message}')
        self._pause_polling.set()
        def yes():
            self._pause_polling.clear()
            on_yes()

        def no():
            self._pause_polling.clear()
            on_no()

        def show():
            self._show_gr_dialog(event_message, yes, no)
        self._main_loop.call_soon_threadsafe(show)

    def _wire_session(self):
        '''
        connect to the session to populate the queue and set the stop and done events 
        '''
        LOGGER.info('wiring session and view')
        self._on_stop()
        stop: Event = Event()
        done: Event = Event()

        async def on_send(record: ChatRecord):
            stop.clear()
            done.clear()
            await self._session.handle_user_message_to_queue(record, self._queue, stop, done)

        def on_interupt():
            self._queue = asyncio.Queue()
            stop.set()

        self._set_on_stop(on_interupt)
        self._set_on_send(on_send)