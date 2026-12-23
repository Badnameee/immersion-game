from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

import pyglet
from pyglet_gamemaker.sprite import SpriteSheet

_media_folder = Path(__file__).parent.parent / 'assets'

_radicals_raw_path = 'Icons_Alchemy.png'
_radicals_path = _radicals_raw_path


class Assets(NamedTuple):
	radicals: SpriteSheet


# Load
pyglet.resource.path = [str(_media_folder)]
pyglet.resource.reindex()  # type: ignore[no-untyped-call]

_radicals = SpriteSheet(_radicals_path, 8, 8, top_down=True, atlas=False)
assets = Assets(_radicals)
