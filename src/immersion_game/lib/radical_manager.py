from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
	from pyglet_gamemaker.sprite import SpriteSheet

	from .character import Character


class RadicalManager:
	"""Manages radicals and the formation of characters from them."""

	spritesheet: SpriteSheet
	info: dict[str, Any]
	radicals: tuple[str, ...]

	def __init__(self, spritesheet: SpriteSheet, info: dict[str, Any]) -> None:
		"""Create a radical manager.

		Args:
			spritesheet (SpriteSheet):
				The spritesheet of radicals
			info (dict[str, Any]):
				The json information for the spritesheet
		"""
		self.spritesheet = spritesheet
		self.info = info
		self.radicals = tuple(self.spritesheet.lookup.keys())

	def is_radical(self, char: Character) -> bool:
		"""Return if the given character is a base radical."""
		return char.char in self.spritesheet.lookup
