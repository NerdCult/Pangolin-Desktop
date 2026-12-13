hello Pangolin Desktop

make this script run.py

```python
'''
Pangolin Desktop must be run from inside a script. 
This is the bare minimum setup. but you can also create your own App Manager instance and register your own components.
'''
import os
from pathlib import Path
from pangolin_desktop.pd_view import run_pangolin_desktop

if __name__ in {"__main__", "__mp_main__"}:
    '''
    Set the working directory. Pangolin Desktop will create support folders and files in the current working directory, and the underlying Pangolin Agent components may search for ./tools, ./skills, and ./db folders. 
    Alternatively just make sure to launch from the directory where you want this saved.
    '''
    os.chdir(Path(__file__).parent)
    run_pangolin_desktop()
```

then run with python run.py

currently requires the repo version of Pangolin Agent and the Pangolin App Core repo.