"""Open this PythonScript's containing folder in File Explorer."""

import os
import sys

# Older PythonScript versions expose the full path in the running frame.
script_path = sys._getframe().f_code.co_filename
if not os.path.isabs(script_path):
    script_path = globals().get("__file__", script_path)
if not os.path.isabs(script_path):
    raise RuntimeError("Run OpenScriptDir from the Python Script menu to locate its folder.")

os.startfile(os.path.dirname(script_path), "explore")
