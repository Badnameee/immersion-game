from __future__ import annotations

import re
from typing import TYPE_CHECKING

from pyglet.math import Vec2
from pyglet_gamemaker import BaseObject
from pyglet_gamemaker.collision import Trigger
from pyglet_gamemaker.gui import Text
from pyglet_gamemaker.types import (
	FLOAT_REGEX,
	AnchorXDynamicPresetValues,
	AnchorYDynamicPresetValues,
)

from . import colors, resource_manager
from .character import Character

if TYPE_CHECKING:
	from pyglet_gamemaker import Scene
	from pyglet_gamemaker.types import (
		Anchor,
		AnchorX,
		AnchorY,
		Point2D,
	)


class Sentence(BaseObject):
	"""Holds a sentence with characters."""

	SPACING = 0
	"""Spacing between each pixel w/o scale"""

	scene: Scene
	words: list[str]
	char_size: float
	char_num: int
	chars: list[Character]
	hovering: bool = False

	_scale: float
	_visible: bool = True

	def __init__(
		self,
		ID: str,
		text: str,
		x: float,
		y: float,
		width: int,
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
			width (int):
				Target size for entire sentence
			scene (Scene):
				The scene sentence is a part of
		"""
		self.ID = ID
		self.scene = scene
		self._pos = x, y

		self._width = width
		self.words = text.split()
		total_spacing = (len(self.words) - 1) * self.SPACING
		self.char_size = (width - total_spacing) / len(self.words)
		self._scale = (
			self.char_size
			/ resource_manager.assets.radical_manager.spritesheet.item_width
		)

		self.char_num = 0
		self.chars = [
			Character.from_sentence(
				resource_manager.assets.character_manager.get_character(word), self
			)
			for word in self.words
		]
		self.translations = []
		for char_num, char in enumerate(self.chars):
			translation = Text(
				f'{self.ID}|Translation {char_num + 1}',
				resource_manager.assets.character_manager.get_user_translate(char),
				char.x + self.char_size / 2,
				char.y - self.char_size / 2,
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
			self.char_size * len(self.chars),
			self.char_size * len(self.chars),
			scene=scene,
			on_mouse_trigger_enter=self.on_mouse_trigger_enter,
			on_mouse_trigger_exit=self.on_mouse_trigger_exit,
		)

	def update_translations(self) -> None:
		"""Refresh translations using updated user translation data."""
		for char_num, char in enumerate(self.chars):
			self.translations[
				char_num
			].text = resource_manager.assets.character_manager.get_user_translate(char)
			if self.hovering:
				char.on_hover_start()

	def _calc_anchor(self) -> None:
		anchor_x: float = self._anchor[0]
		anchor_y: float = self._anchor[1]

		# Dynamic
		if isinstance(self.raw_anchor[0], str):
			# Original dynamic anchor
			if self.raw_anchor[0] in AnchorXDynamicPresetValues:
				anchor_x = self.CONVERT_DYNAMIC[self.raw_anchor[0]] * self.width  # type: ignore[index]
			elif re.fullmatch(FLOAT_REGEX, self.raw_anchor[0]):
				anchor_x = float(self.raw_anchor[0]) * self.width
			else:
				raise ValueError(
					f'"Text.anchor_x" must be either one of {AnchorXDynamicPresetValues} or a string representing a float, not "{self.raw_anchor[0]}".'
				)
		# Static
		if isinstance(self.raw_anchor[0], float | int):
			anchor_x = self.raw_anchor[0]

		# Dynamic
		if isinstance(self.raw_anchor[1], str):
			# Original dynamic anchor
			if self.raw_anchor[1] in AnchorYDynamicPresetValues:
				anchor_y = self.CONVERT_DYNAMIC[self.raw_anchor[1]] * self.height  # type: ignore[index]
			elif re.fullmatch(FLOAT_REGEX, self.raw_anchor[1]):
				anchor_y = float(self.raw_anchor[1]) * self.height
			else:
				raise ValueError(
					f'"Text.anchor_y" must be either one of {AnchorYDynamicPresetValues} or a string representing a float, not "{self.raw_anchor[1]}".'
				)
		# Static
		if isinstance(self.raw_anchor[1], float | int):
			anchor_y = self.raw_anchor[1]

		self._anchor = anchor_x, anchor_y

		# Refresh position
		self.pos = self._pos

	def on_mouse_trigger_enter(  # noqa: D102
		self, trigger: Trigger, x: int, y: int, MTV: Vec2
	) -> None:
		# print(f'Hover Start @ {(x, y)=}')
		self.hovering = True
		for char in self.chars:
			char.on_hover_start()
		for translation in self.translations:
			translation.visible = True

	def on_mouse_trigger_exit(self, trigger: Trigger, x: int, y: int) -> None:  # noqa: D102
		# print(f'Hover End @ {(x, y)=}')
		self.hovering = False
		for char in self.chars:
			char.on_hover_end()
		for translation in self.translations:
			translation.visible = False

	def enable(self, update_translations: bool = False) -> None:  # noqa: D102
		if update_translations:
			self.update_translations()
		self.hover_trigger.enable()

	def disable(self) -> None:  # noqa: D102
		self.hover_trigger.disable()

	@property
	def x(self) -> float:  # noqa: D102
		return self._pos[0]

	@x.setter
	def x(self, val: float) -> None:
		change = val - self._pos[0]
		self._pos = val, self._pos[1]
		if change:
			for char in self.chars:
				char.x += change
			for translation in self.translations:
				translation.x += change

	@property
	def y(self) -> float:  # noqa: D102
		return self._pos[1]

	@y.setter
	def y(self, val: float) -> None:
		change = val - self._pos[1]
		self._pos = self._pos[0], val
		if change:
			for char in self.chars:
				char.y += change
			for translation in self.translations:
				translation.y += change

	@property
	def pos(self) -> Point2D:  # noqa: D102
		return self._pos

	@pos.setter
	def pos(self, val: Point2D) -> None:
		self.x = val[0]
		self.y = val[1]

	@property
	def anchor_x(self) -> float:  # noqa: D102
		return self._anchor[0]

	@anchor_x.setter
	def anchor_x(self, val: AnchorX) -> None:
		self.raw_anchor = val, self.raw_anchor[1]
		self._calc_anchor()

	@property
	def anchor_y(self) -> float:  # noqa: D102
		return self._anchor[1]

	@anchor_y.setter
	def anchor_y(self, val: AnchorY) -> None:
		self.raw_anchor = self.raw_anchor[0], val
		self._calc_anchor()

	@property
	def anchor(self) -> Point2D:  # noqa: D102
		return self._anchor

	@anchor.setter
	def anchor(self, val: Anchor) -> None:
		self.raw_anchor = val
		self._calc_anchor()

	@property
	def width(self) -> float:  # noqa: D102
		if self.char_num == 0:
			return 0
		return self.chars[-1].x + self.chars[-1].width - self.chars[0].x

	@property
	def height(self) -> float:  # noqa: D102
		if self.char_num == 0:
			return 0
		return self.chars[0].height

	@property
	def scale(self) -> float:  # noqa: D102
		return self._scale

	@property
	def visible(self) -> bool:  # noqa: D102
		return self._visible

	@visible.setter
	def visible(self, val: bool) -> None:
		self._visible = val
		for char in self.chars:
			char.visible = val
