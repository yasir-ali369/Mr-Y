"""MR Y studio. A folder under shorts/ (vertical YouTube Short) switches the whole studio to 1080x1920.
STUDIO_FORMAT=short|long can also be set by hand."""
import os as _os
import sys as _sys

if "STUDIO_FORMAT" not in _os.environ:
    _os.environ["STUDIO_FORMAT"] = "short" if any(a.replace("\\", "/").startswith("shorts/") or "/shorts/" in a
                                                    for a in _sys.argv[1:]) else "long"
