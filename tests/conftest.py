import os
import sys

# Auf dem Mac ohne sichtbare Fenster testen, aber mit den 72 dpi, mit denen macOS Schrift
# wirklich darstellt (offscreen nimmt sonst 96 dpi an – die Mac-Schrift wäre zu groß).
# Echte Fenster würde macOS auf die Bildschirmhöhe kürzen, was manche Tests verfälscht.
if sys.platform == "darwin":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("QT_FONT_DPI", "72")
