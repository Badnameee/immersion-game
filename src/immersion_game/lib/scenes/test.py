# ruff: noqa

from __future__ import annotations

from typing import Any

import pyglet
from pyglet_gamemaker import Scene
from pyglet_gamemaker.collision import HitboxCircle, Rect
from pyglet_gamemaker.sprite import Sprite

from .. import resource_manager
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

		self.img_num = 0
		self.img = Sprite(
			'test',
			resource_manager.assets.radical_manager.spritesheet[self.img_num],
			self.window.width / 2,
			self.window.height / 2,
			scene=self,
			subpixel=True,
		)

		self.img.scale = 10
		self.img.anchor = '.5', '.5'

		self.anchor = HitboxCircle(
			'anchor',
			*self.img.pos,
			5,
			scene=self,
			group=self.UI_group,
		)

	def update(self, dt):
		self.img.rotation += 90 * dt

	def change_img(self, dt):
		self.img_num += 1
		self.img_num %= len(
			resource_manager.assets.radical_manager.spritesheet.image_grid
		)
		self.img.image = resource_manager.assets.radical_manager.spritesheet[
			self.img_num
		]

	def enable(self, *args: Any, **kwargs: Any) -> None:
		pyglet.clock.schedule_interval(self.update, 1 / 60)
		pyglet.clock.schedule_interval(self.change_img, 1)

	def disable(self) -> None:
		pyglet.clock.unschedule(self.update)
		pyglet.clock.unschedule(self.change_img)


class TestScene2(Scene):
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
			list(resource_manager.assets.character_manager.system_dict.keys()),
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

	def enable(self, *args: Any, **kwargs: Any) -> None:
		pyglet.clock.schedule_interval(self.update, 1 / 60)
		pyglet.clock.schedule_interval(self.change_img, 1)

	def disable(self) -> None:
		pyglet.clock.unschedule(self.update)
		pyglet.clock.unschedule(self.change_img)
