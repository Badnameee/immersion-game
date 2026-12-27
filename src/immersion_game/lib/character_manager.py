from __future__ import annotations

from typing import TYPE_CHECKING

from pyglet_gamemaker.sprite import Sprite

if TYPE_CHECKING:
	from pyglet_gamemaker.types import Anchor

	from .character import Character
	from .radical_manager import RadicalManager


class CharacterManager:
	"""Manages characters and the radical formation of them."""

	RADICAL_TRANSFORM = {
		1: (((0, 0), (1, 1)),),
		2: (((0, 0), (0.5, 1)), ((0.5, 0), (0.5, 1))),
	}
	"""Stores the transform information for radicals in a character depending on how many radicals there are.

	Format: { {# radicals}: ( ({position}, {scale}) , ...) }
	"""

	def __init__(
		self,
		user_dict: dict[str, str],
		system_dict: dict[str, str],
		radical_manager: RadicalManager,
	) -> None:
		"""Create a character manager.

		Args:
			user_dict (dict[str, str]):
				User translation dictionary
			system_dict (dict[str, str]):
				System (correct) translation dictionary
			radical_manager (RadicalManager):
				Radical manager
		"""
		self.user_dict, self.system_dict = user_dict, system_dict
		self.user_reverse_dict = {v: k for k, v in user_dict.items()}
		self.system_reverse_dict = {v: k for k, v in system_dict.items()}
		self.radical_manager = radical_manager

		self.chars = ('Court|+7',)  # radical_manager.radicals
		self.all_chars = radical_manager.radicals + self.chars

		self.char_to_radicals = {char: char.split('|') for char in self.chars}
		self.all_char_to_radicals = {char: char.split('|') for char in self.all_chars}

	def get_radical_sprites(
		self,
		char: Character,
		x: float,
		y: float,
		scale: float,
		anchor: Anchor,
	) -> list[Sprite]:
		"""Get a list of radical sprites for the character.

		Args:
			char (Character):
				The native character
			x (float):
				X pos
			y (float):
				Y pos
			scale (float):
				Scale of character
			anchor (Anchor):
				Anchor position of character

		Returns:
			list[Sprite]: The sprites
		"""
		radicals = self.get_radicals(char)
		sprites = []

		for radical_num, radical in enumerate(radicals):
			radical_sprite = Sprite(
				f'{char.ID}|{radical_num + 1}',
				self.radical_manager.spritesheet[radical],
				x
				+ self.RADICAL_TRANSFORM[len(radicals)][radical_num][0][0] * char.size,
				y
				+ self.RADICAL_TRANSFORM[len(radicals)][radical_num][0][1] * char.size,
				scene=char.scene,
				group=char.scene.text_group,
				anchor=anchor,
			)
			radical_sprite.scale_x = (
				scale * self.RADICAL_TRANSFORM[len(radicals)][radical_num][1][0]
			)
			radical_sprite.scale_y = (
				scale * self.RADICAL_TRANSFORM[len(radicals)][radical_num][1][1]
			)

			sprites.append(radical_sprite)

		return sprites

	def get_radicals(self, char: Character) -> list[str]:
		"""Get all radicals for a native character."""
		return self.all_char_to_radicals.get(char.char, [])

	def get_character(self, word: str) -> str:
		"""Get native character from translated word."""
		return self.system_reverse_dict[word]

	def char_in_notebook(self, char: Character) -> bool:
		"""Return if a native character has been translated by user."""
		return char.char in self.user_dict

	def get_user_translate(self, char: Character) -> str:
		"""Return user translation of character."""
		return self.user_dict.get(char.char, '...')

	def set_user_translate(self, char: Character, translation: str) -> None:
		"""Set user translation of a character."""
		self.user_dict[char.char] = translation.lower()
