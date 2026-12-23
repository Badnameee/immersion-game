from __future__ import annotations

from typing import Any

import pyglet
from pyglet.gl import GL_NEAREST, GL_TEXTURE_MAG_FILTER, glBindTexture, glTexParameteri
from pyglet_gamemaker import Scene
from pyglet_gamemaker.collision import HitboxCircle, Rect
from pyglet_gamemaker.sprite import Sprite

from .. import resource_manager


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
			resource_manager.assets.radicals[self.img_num],
			self.window.width / 2,
			self.window.height / 2,
			scene=self,
			subpixel=True,
		)

		tex = resource_manager.assets.radicals.img
		glBindTexture(tex.target, tex.id)
		glTexParameteri(tex.target, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
		glBindTexture(tex.target, 0)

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
		self.img_num %= len(resource_manager.assets.radicals.image_grid)
		self.img.image = resource_manager.assets.radicals[self.img_num]

	def enable(self, *args: Any, **kwargs: Any) -> None:
		pyglet.clock.schedule_interval(self.update, 1 / 60)
		pyglet.clock.schedule_interval(self.change_img, 1)

	def disable(self) -> None:
		pyglet.clock.unschedule(self.update)
		pyglet.clock.unschedule(self.change_img)
