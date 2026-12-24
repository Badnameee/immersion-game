from __future__ import annotations

from lib.scenes.test import TestScene2
from pyglet.window import Window as PyWindow  # noqa: F401
from pyglet_gamemaker import Window

# window = Window(1920, 1080, style=PyWindow.WINDOW_STYLE_BORDERLESS)
window = Window(640, 480)
window.add_scene(TestScene2('test'))

window.run()
