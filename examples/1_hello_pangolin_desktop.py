# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import os
from pathlib import Path
from pangolin_desktop.pd_view import run_pangolin_desktop

if __name__ in {"__main__", "__mp_main__"}:
    # Pangolin Desktop creates support folders (./tools, ./skills, ./db, etc.)
    # relative to the current working directory, so launch from the folder
    # where you want those to live.
    os.chdir(Path(__file__).parent)
    run_pangolin_desktop()