from __future__ import annotations

from turtle import update
from typing import TYPE_CHECKING

from pyglet.math import Vec2
from pyglet_gamemaker import colors
from pyglet_gamemaker.collision import Trigger
from pyglet_gamemaker.gui import Text

from . import resource_manager
from .character import Character

if TYPE_CHECKING:
	from pyglet_gamemaker import Scene


class Sentence:
	"""Holds a sentence with characters."""

	hovering: bool = False

	SPACING = 5

	def __init__(
		self,
		ID: str,
		text: str,
		x: float,
		y: float,
		char_size: int,
		scene: Scene,
	) -> None:
		"""Create a sentence.

		Args:
			ID (str):
				Sentence ID
			text (str):
				Translated sentence
			x (float):
				X position of left of sentence
			y (float):
				Y position of bottom of sentence
			char_size (int):
				Target size for each characters
			scene (Scene):
				The scene sentence is a part of
		"""
		self.ID = ID
		self.scene = scene

		self.char_size = char_size
		self.scale = (
			char_size / resource_manager.assets.radical_manager.spritesheet.item_width
		)

		self.char_num = 0

		self.x, self.y = x, y

		self.chars = [Character.from_sentence(resource_manager.assets.character_manager.get_character(word), self) for word in text.split()]
		self.translations = []
		for char_num, char in enumerate(self.chars):
			translation = Text(
				f'{self.ID}|Translation {char_num + 1}',
				resource_manager.assets.character_manager.get_user_translate(char),
				char.x + char_size / 2,
				char.y - char_size / 2,
				colors.BLACK,
				scene=scene,
				anchor=('.5', '.5'),
				font_info=resource_manager.assets.font_info,
			)
			translation.scale = self.scale
			translation.visible = False
			self.translations.append(translation)

		self.hover_trigger = Trigger.from_rect(
			f'{self.ID}|Hover Trigger',
			self.x,
			self.y,
			char_size * len(self.chars),
			char_size * len(self.chars),
			scene=scene,
			on_mouse_trigger_enter=self.on_mouse_trigger_enter,
			on_mouse_trigger_exit=self.on_mouse_trigger_exit,
		)

	def update_translations(self) -> None:
		for char_num, char in enumerate(self.chars):
			self.translations[char_num].text = resource_manager.assets.character_manager.get_user_translate(char)
			if self.hovering:
				char.on_hover_start()

	def on_mouse_trigger_enter(self, trigger: Trigger, x: int, y: int, MTV: Vec2) -> None:  # noqa: D102
		print(f'Hover Start @ {(x, y)=}')
		self.hovering = True
		for char in self.chars:
			char.on_hover_start()
		for translation in self.translations:
			translation.visible = True

	def on_mouse_trigger_exit(self, trigger: Trigger, x: int, y: int) -> None:  # noqa: D102
		print(f'Hover End @ {(x, y)=}')
		self.hovering = False
		for char in self.chars:
			char.on_hover_end()
		for translation in self.translations:
			translation.visible = False

	def enable(self, update_translations: bool = False) -> None:
		if update_translations:
			self.update_translations()
		self.hover_trigger.enable()
	def disable(self) -> None:
		self.hover_trigger.disable()
