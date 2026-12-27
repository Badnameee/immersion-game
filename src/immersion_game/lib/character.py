from __future__ import annotations

import re
from typing import TYPE_CHECKING

from pyglet_gamemaker import BaseObject, Scene
from pyglet_gamemaker.sprite import Sprite
from pyglet_gamemaker.types import (
	FLOAT_REGEX,
	AnchorXDynamicPresetValues,
	AnchorYDynamicPresetValues,
)

from . import colors, resource_manager

if TYPE_CHECKING:
	from typing import Self

	from pyglet_gamemaker.types import Anchor, AnchorX, AnchorY, Point2D

	from .sentence import Sentence


class Character(BaseObject):
	"""Holds a single character and manages radical sprites."""

	scene: Scene
	radical_sprites: list[Sprite]

	_scale: float
	_visible: bool = True
	_char: str = ''

	def __init__(
		self,
		ID: str,
		char: str,
		x: float,
		y: float,
		scale: float,
		anchor: Anchor,
		scene: Scene,
	) -> None:
		"""Create a character.

		Args:
			ID (str):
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
		self.scene = scene
		self._char = char
		self._pos = x, y
		self._scale = scale

		self.radical_sprites = (
			resource_manager.assets.character_manager.get_radical_sprites(
				self, x, y, scale, anchor
			)
		)

		self.anchor = anchor

	@classmethod
	def from_sentence(cls, char: str, sentence: Sentence) -> Self:
		"""Create a character intended for use in a sentence. Utilizes and automatically increments `sentence.char_num`.

		Args:
			char (str):
				The character (the internal representation)
			sentence (Sentence):
				The sentence character belongs to
		"""
		obj = cls(
			f'{sentence.ID}|{sentence.char_num + 1}',
			char,
			sentence.x + (sentence.char_size + sentence.SPACING*sentence.scale) * sentence.char_num,
			sentence.y,
			sentence.scale,
			(0, 0),
			sentence.scene,
		)  # fmt: skip
		sentence.char_num += 1  # Increment automatically for convenience
		return obj

	def _calc_anchor(self) -> None:
		anchor_x: float = self._anchor[0]
		anchor_y: float = self._anchor[1]

		# Dynamic
		if isinstance(self.raw_anchor[0], str):
			# Original dynamic anchor
			if self.raw_anchor[0] in AnchorXDynamicPresetValues:
				anchor_x = self.CONVERT_DYNAMIC[self.raw_anchor[0]] * self.size  # type: ignore[index]
			elif re.fullmatch(FLOAT_REGEX, self.raw_anchor[0]):
				anchor_x = float(self.raw_anchor[0]) * self.size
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
				anchor_y = self.CONVERT_DYNAMIC[self.raw_anchor[1]] * self.size  # type: ignore[index]
			elif re.fullmatch(FLOAT_REGEX, self.raw_anchor[1]):
				anchor_y = float(self.raw_anchor[1]) * self.size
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

	def enable(self) -> None: ...  # noqa: D102

	def disable(self) -> None: ...  # noqa: D102

	@property
	def x(self) -> float:  # noqa: D102
		return self._pos[0]

	@x.setter
	def x(self, val: float) -> None:
		change = val - self._pos[0]
		self._pos = val, self._pos[1]
		if change:
			for radical in self.radical_sprites:
				radical.x += change

	@property
	def y(self) -> float:  # noqa: D102
		return self._pos[1]

	@y.setter
	def y(self, val: float) -> None:
		change = val - self._pos[1]
		self._pos = self._pos[0], val
		if change:
			for radical in self.radical_sprites:
				radical.y += change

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
	def size(self) -> float:  # noqa: D102
		return (
			resource_manager.assets.radical_manager.spritesheet.item_width * self._scale
		)

	@size.setter
	def size(self, val: float) -> None:
		self.scale = (
			val / resource_manager.assets.radical_manager.spritesheet.item_width
		)

	@property
	def scale(self) -> float:  # noqa: D102
		return self._scale

	@scale.setter
	def scale(self, val: float) -> None:
		self._scale = val
		for radical in self.radical_sprites:
			radical.scale = val

	@property
	def visible(self) -> bool:  # noqa: D102
		return self._visible

	@visible.setter
	def visible(self, val: bool) -> None:
		self._visible = val
		for sprite in self.radical_sprites:
			sprite.visible = val

	@property
	def char(self) -> str:  # noqa: D102
		return self._char

	@char.setter
	def char(self, val: str) -> None:
		self._char = val
		self.radical_sprites = (
			resource_manager.assets.character_manager.get_radical_sprites(
				self, self.x, self.y, self.scale, self.raw_anchor
			)
		)
