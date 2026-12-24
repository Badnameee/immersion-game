from __future__ import annotations

from typing import TYPE_CHECKING, Any

from pyglet_gamemaker.sprite import Sprite

if TYPE_CHECKING:
	from pyglet_gamemaker.sprite import SpriteSheet

	from .character import Character


class RadicalManager:
	"""Manages radicals and the formation of character from them."""

	RADICAL_TRANSFORM = {
		1: (((0, 0), (1, 1)),),
		2: (((0, 0), (0.5, 1)), ((0.5, 0), (0.5, 1))),
	}
	"""Stores the transform information for radicals in a character depending on how many radicals there are.

	Format: { {# radicals}: ({position}, {scale}, ...) }
	"""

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

		self.char_to_radicals = {radical: (radical,) for radical in spritesheet.lookup}
		self.char_to_radicals['test'] = ('ADOFAI', 'Geyser')

	def is_radical(self, char: Character) -> bool:
		"""Return if the given character is a base radical."""
		return char.char in self.spritesheet.lookup

	def get_radical_sprites(
		self,
		char: Character,
		x: float,
		y: float,
		scale: float,
	) -> list[Sprite]:
		"""Get a list of radical sprites for the character.
		
		Args:
			char (Character):
				The character
			x (float):
				x position of left
			y (float):
				y position of bottom
			scale (float):
				scale of characters
		
		Returns:
			list[Sprite]: The sprites
		"""
		radicals = self.get_radicals(char)
		sprites = []

		for radical_num, radical in enumerate(radicals):
			radical_sprite = Sprite(
				f'{char.ID}|{radical_num+1}',
				self.spritesheet[radical],
				x + self.RADICAL_TRANSFORM[len(radicals)][radical_num][0][0]*char.sentence.char_width,
				y + self.RADICAL_TRANSFORM[len(radicals)][radical_num][0][1]*char.sentence.char_width,
				scene=char.sentence.scene,
			)
			radical_sprite.scale_x = scale * self.RADICAL_TRANSFORM[len(radicals)][radical_num][1][0]
			radical_sprite.scale_y = scale * self.RADICAL_TRANSFORM[len(radicals)][radical_num][1][1]

			sprites.append(radical_sprite)

		return sprites

	def get_radicals(self, char: Character) -> tuple[str]:
		"""Get all radicals for a character."""
		return self.char_to_radicals[char.char]
