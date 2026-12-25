# ruff: noqa

from __future__ import annotations

from typing import Any

import pyglet
from pyglet.event import EVENT_HANDLED, EVENT_UNHANDLED
from pyglet_gamemaker import Scene
from pyglet_gamemaker.collision import HitboxCircle, Rect
from pyglet_gamemaker.sprite import Sprite

from .. import resource_manager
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
			'i am him',
			10,
			240,
			48*3,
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

	def update(self, dt): ...

	def change_img(self, dt): ...

	def on_key_press(self, symbol: int, modifiers: int) -> bool:
		if symbol == key.N:
			self.change_scene('Notebook')
			return EVENT_HANDLED
		return EVENT_UNHANDLED

	def enable(self, *args: Any, **kwargs: Any) -> None:
		pyglet.clock.schedule_interval(self.update, 1 / 60)
		pyglet.clock.schedule_interval(self.change_img, 1)
		self.window.push_handlers(self.on_key_press)
		self.sentence.enable()

	def disable(self) -> None:
		pyglet.clock.unschedule(self.update)
		pyglet.clock.unschedule(self.change_img)
		self.window.remove_handlers(self.on_key_press)
		self.sentence.disable()
