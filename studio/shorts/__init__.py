"""One module per YouTube Short (shNNN_slug.py). Every module here is imported automatically, so a new Short only
needs its own file. Each Short has its OWN look (colours, drawing style, motion) - see docs/SHORTS_RULES.md."""
import importlib
import pkgutil

for _m in sorted(m.name for m in pkgutil.iter_modules(__path__)):
    if _m.startswith("sh"):
        importlib.import_module(f"{__name__}.{_m}")
