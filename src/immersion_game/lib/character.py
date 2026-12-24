from __future__ import annotations

from typing import TYPE_CHECKING

from pyglet_gamemaker import colors
from pyglet_gamemaker.sprite import Sprite

from . import resource_manager

if TYPE_CHECKING:
	from .radical_manager import RadicalManager
	from .sentence import Sentence


class Character:
	"""Holds a single character and manages radical sprites."""

	char: str
	sentence: Sentence

	ID: str
	x: int
	y: int
	radical_manager: RadicalManager
	radical_sprites: list[Sprite]

	def __init__(self, char: str, sentence: Sentence) -> None:
		"""Create a character.

		Args:
			char (str):
				The character (the internal representation)
			sentence (Sentence):
				The sentence character belongs to
		"""
		self.char, self.sentence = char, sentence

		self.ID = f'{sentence.ID}|{sentence.char_num + 1}'
		self.x, self.y = (
			sentence.x + sentence.char_num * sentence.char_size,
			sentence.y,
		)

		self.radical_sprites = (
			resource_manager.assets.character_manager.get_radical_sprites(
				self, self.x, self.y, sentence.scale
			)
		)
		self.sentence.char_num += 1

	def on_hover_start(self) -> None:  # noqa: D102
		color = (
			(200, 200, 200, 255)
			if resource_manager.assets.character_manager.word_in_notebook(self)
			else colors.WHITE
		)
		for sprite in self.radical_sprites:
			sprite.color = color

	def on_hover_end(self) -> None:  # noqa: D102
		for sprite in self.radical_sprites:
			sprite.color = colors.WHITE

	def __format__(self, format_spec: str) -> str:
		return self.char.__format__(format_spec)

	def __str__(self) -> str:
		return self.char
