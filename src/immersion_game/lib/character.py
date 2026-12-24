from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from pyglet_gamemaker.sprite import Sprite

from . import resource_manager

if TYPE_CHECKING:
	from .radical_manager import RadicalManager
	from .sentence import Sentence


@dataclass
class Character:
	"""Holds a single character and radical sprites."""
	char: str
	sentence: Sentence = field(compare=False)

	ID: str = field(init=False)
	x: int = field(init=False, compare=False)
	y: int = field(init=False, compare=False)
	radical_manager: RadicalManager = field(init=False, compare=False)
	radical_sprites: list[Sprite] = field(
		default_factory=list, init=False, compare=False
	)

	def __post_init__(self) -> None:
		self.ID = f'{self.sentence.ID}|{self.sentence.char_num + 1}'
		self.x, self.y = (
			self.sentence.x + self.sentence.char_num * self.sentence.char_width,
			self.sentence.y,
		)
		self.radical_sprites = (
			resource_manager.assets.radical_manager.get_radical_sprites(
				self, self.x, self.y, self.sentence.scale
			)
		)
		self.sentence.char_num += 1

	def __format__(self, format_spec: str) -> str:
		return self.char.__format__(format_spec)

	def __str__(self) -> str:
		return self.char
