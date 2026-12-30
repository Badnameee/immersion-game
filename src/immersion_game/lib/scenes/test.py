# ruff: noqa

from __future__ import annotations

from typing import Any

import pyglet
from pyglet_gamemaker import Scene
from pyglet_gamemaker.collision import HitboxCircle, Rect

from pyglet.window import key
from ..sentence import Sentence


class TestScene(Scene):
	def initialize(self) -> None:
		self.bg = Rect(
			'bg',
			0,
			0,
			self.window.width,
			self.window.height,
			(255, 255, 255, 100),
			scene=self,
			group=self.bg_group,
		)

		self.sentence = Sentence(
			'TestSentence',
			'sun moon',
			10,
			240,
			self.window.width / 4,
			self,
		)

		self.anchor = HitboxCircle(
			'anchor',
			self.sentence.x,
			self.sentence.y,
			5,
			scene=self,
			group=self.UI_group,
		)

	def update(self, dt: float) -> None: ...

	def on_key_press(self, symbol: int, modifiers: int) -> bool:
		if symbol == key.N:
			self.change_scene('Notebook', self.name)
			return True
		return False

	def enable(self, update_translations: bool = False) -> None:
		pyglet.clock.schedule_interval(self.update, 1 / 60)
		self.window.push_handlers(self.on_key_press)
		self.sentence.enable(update_translations)

	def disable(self) -> None:
		pyglet.clock.unschedule(self.update)
		self.window.remove_handlers(self.on_key_press)
		self.sentence.disable()
