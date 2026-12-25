from __future__ import annotations

from lib.scenes.notebook import Notebook
from lib.scenes.test import TestScene
from pyglet.window import Window as PyWindow  # noqa: F401
from pyglet_gamemaker import Window

# window = Window(1920, 1080, style=PyWindow.WINDOW_STYLE_BORDERLESS)
window = Window(960, 540)#, resizable=True)
window.add_scene(TestScene('test'))
window.add_scene(Notebook('Notebook'))

window.run()
