from __future__ import annotations

from typing import TYPE_CHECKING

from pyglet_gamemaker import Scene, colors
from pyglet_gamemaker.sprite import Sprite

from . import resource_manager

if TYPE_CHECKING:
	from typing import Self

	from pyglet_gamemaker.types import Anchor

	from .sentence import Sentence


class Character:
	"""Holds a single character and manages radical sprites."""

	ID: str
	char: str
	x: int
	y: int

	radical_sprites: list[Sprite]

	_char: str = ''
	_visible: bool = True

	def __init__(
		self,
		ID: int,
		char: str,
		x: float,
		y: float,
		scale: float,
		anchor: Anchor,
		scene: Scene,
	) -> None:
		"""Create a character.

		Args:
			ID (int):
				The ID for differentiating instances of same character (or debugging))
			char (str):
				The character to represent
			x (float):
				X pos
			y (float):
				Y pos
			scale (float):
				Scale of character
			anchor (Anchor):
				Anchor position
			scene (Scene):
				Scene character is attached to
		"""
		self.ID = ID
		self._char = char
		self.x, self.y = x, y
		self.scale = scale
		self.size = (
			scale * resource_manager.assets.radical_manager.spritesheet.item_width
		)
		self.anchor = anchor
		self.scene = scene

		self.radical_sprites = (
			resource_manager.assets.character_manager.get_radical_sprites(
				self, self.x, self.y, scale
			)
		)

	@classmethod
	def from_sentence(cls, char: str, sentence: Sentence) -> Self:
		"""Create a character intended for use in a sentence. Utilizes and automatically increments `sentence.char_num`.

		Args:
			char (str):
				The character (the internal representation)
			sentence (Sentence):
				The sentence character belongs to
		"""
		char = cls(
			f'{sentence.ID}|{sentence.char_num + 1}',
			char,
			sentence.x + (sentence.char_size + sentence.SPACING) * sentence.char_num,
			sentence.y,
			sentence.scale,
			(0, 0),
			sentence.scene,
		)
		sentence.char_num += 1  # Increment automatically for convenience
		return char

	def on_hover_start(self) -> None:  # noqa: D102
		color = (
			(200, 200, 200, 255)
			if resource_manager.assets.character_manager.char_in_notebook(self)
			else colors.WHITE
		)
		for sprite in self.radical_sprites:
			sprite.color = color

	def on_hover_end(self) -> None:  # noqa: D102
		for sprite in self.radical_sprites:
			sprite.color = colors.WHITE

	@property
	def char(self) -> str:  # noqa: D102
		return self._char

	@char.setter
	def char(self, val: str) -> None:
		self._char = val
		self.radical_sprites = (
			resource_manager.assets.character_manager.get_radical_sprites(
				self, self.x, self.y, self.scale
			)
		)

	@property
	def visible(self) -> bool:  # noqa: D102
		return self._visible

	@visible.setter
	def visible(self, val: bool) -> None:
		self._visible = val
		for sprite in self.radical_sprites:
			sprite.visible = val
