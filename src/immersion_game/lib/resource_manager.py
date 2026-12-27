"""Responsible for loading and holding assets."""

from __future__ import annotations

import itertools
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

import pyglet
from pyglet_gamemaker import BaseObject
from pyglet_gamemaker.resources import set_min_mag_nearest
from pyglet_gamemaker.sprite import SpriteSheet
from pyglet_gamemaker.types import FontInfo

from .character_manager import CharacterManager
from .radical_manager import RadicalManager

if TYPE_CHECKING:
	from typing import Any

ASSETS = Path(__file__).parent.parent / 'assets'
DATA = Path(__file__).parent.parent / 'data'


@dataclass
class Assets:
	"""Holds parsed assets used globally."""

	radical_manager: RadicalManager = field(init=False)
	character_manager: CharacterManager = field(init=False)
	font: str = 'Segoe UI'
	default_font_size: int = 4
	font_info: FontInfo = font, default_font_size


def load_spritesheet(file_path: str) -> tuple[SpriteSheet, dict[str, Any]]:
	"""Load a spritesheet and the associated json config file.

	Args:
		file_path (str):
			The path (extension irrelevant) to the spritesheet/json

	Returns:
		tuple[SpriteSheet, dict[str, Any]]: The Spritesheet and dumped json data
	"""
	path = Path(file_path)

	# Load spritesheet
	spritesheet = SpriteSheet(
		path.with_suffix('.png'), 8, 8, top_down=True, atlas=False
	)

	# Load json
	with open(DATA / path.with_suffix('.json')) as file:
		spritesheet_info = json.load(file)

	# Name spritesheet
	names = itertools.chain.from_iterable(spritesheet_info['names'])
	spritesheet.name(*names)
	spritesheet.lookup.pop('_', 0)

	return spritesheet, spritesheet_info


pyglet.resource.path = [str(ASSETS)]
pyglet.resource.reindex()  # type: ignore[no-untyped-call]

assets = Assets()
assets.radical_manager = RadicalManager(*load_spritesheet('Icons_Alchemy2'))
set_min_mag_nearest(assets.radical_manager.spritesheet.img)

_user_dict = {}
_system_dict = {'Moon': 'i', '4u': 'am', 'Court|+7': 'him'}
assets.character_manager = CharacterManager(
	_user_dict, _system_dict, assets.radical_manager
)

BaseObject.DEFAULT_FONT_SIZE = assets.default_font_size
BaseObject.DEFAULT_FONT_INFO = assets.font_info
