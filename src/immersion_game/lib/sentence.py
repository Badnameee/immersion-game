from __future__ import annotations

from typing import TYPE_CHECKING

from pyglet.math import Vec2

from . import resource_manager
from .character import Character

if TYPE_CHECKING:
	from pyglet_gamemaker import Scene


class Sentence:
	"""Holds a sentence with characters."""

	def __init__(
		self,
		ID: str,
		chars: list[str],
		x: float,
		y: float,
		char_width: int,
		scene: Scene,
	) -> None:
		"""Create a sentence.

		Args:
			ID (str):
				Sentence ID
			chars (list[str]):
				list of char names in the sentence
			x (float):
				X position of left of sentence
			y (float):
				Y position of bottom of sentence
			char_width (int):
				Target width for each characters
			scene (Scene):
				The scene sentence is a part of
		"""
		self.ID = ID
		self.scene = scene
		self.radical_manager = resource_manager.assets.radical_manager

		self.char_width = char_width
		self.scale = self.char_width / self.radical_manager.spritesheet.item_width

		self.char_num = 0

		self.x, self.y = x, y

		self.chars = [Character(char, self) for char in chars]

	def on_mouse_trigger_enter(self, x: int, y: int, MTV: Vec2) -> None:  # noqa: D102
		print(f'Hover @ {(x, y)=}') # noqa: T201
