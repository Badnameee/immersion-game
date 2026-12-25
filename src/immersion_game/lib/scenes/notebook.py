from __future__ import annotations

from collections.abc import Generator
from typing import Any

from pyglet.math import Vec2
from pyglet_gamemaker import Scene, colors
from pyglet_gamemaker.collision import Rect, Trigger

from .. import resource_manager
from ..character import Character


class Notebook(Scene):
	MARGINS = 10  # px
	CHAR_SCALE = 5

	def initialize(self) -> None:
		self.bg = Rect(
			'Notebook BG',
			0,
			0,
			self.window.width,
			self.window.height,
			(231, 201, 169),
			scene=self,
			group=self.bg_group,
		)

		self.left = Rect(
			'Notebook Left',
			self.MARGINS,
			self.MARGINS,
			self.window.width / 2 - self.MARGINS * 3 / 2,
			self.window.height - self.MARGINS * 2,
			colors.WHITE,
			scene=self,
			group=self.UI_bg_group,
			auto_collide=False,
		)

		all_chars = (
			char for char in resource_manager.assets.character_manager.all_chars
		)
		self.page1 = NotebookPage(
			self,
			1,
			all_chars,
			self.CHAR_SCALE,
		)

	def enable(self, *args: Any, **kwargs: Any) -> None: ...
	def disable(self) -> None: ...


class NotebookPage:
	BG_MARGINS = Notebook.MARGINS
	MARGINS = 25
	HITBOX_MARGINS = Notebook.CHAR_SCALE
	SPACING = HITBOX_MARGINS * 3

	chars: list[Character]

	def __init__(
		self,
		notebook: Notebook,
		page_num: int,
		chars: Generator[str, None, None],
		scale: float,
	) -> None:
		self.ID = f'Notebook|{page_num}'
		self.page_num = page_num
		self.window = notebook.window

		self.right = Rect(
			f'{self.ID}|bg',
			self.window.width / 2 + self.BG_MARGINS / 2,
			self.BG_MARGINS,
			self.window.width / 2 - self.BG_MARGINS * 3 / 2,
			self.window.height - self.BG_MARGINS * 2,
			colors.WHITE,
			scene=notebook,
			group=notebook.UI_bg_group,
			auto_collide=False,
		)

		# Create characters
		self.chars = []
		x = start_x = self.right.x + self.MARGINS + self.HITBOX_MARGINS
		y = self.right.y + self.right.height - self.MARGINS - self.HITBOX_MARGINS
		for char_num, char_str in enumerate(chars):
			char = Character(
				f'{self.ID}|{char_num}', char_str, x, y, scale, (0, '1'), notebook
			)
			self.chars.append(char)

			x += char.size + self.HITBOX_MARGINS + self.SPACING + self.HITBOX_MARGINS
			# Wrap if card will go too close or past edge
			if x + char.size + self.HITBOX_MARGINS + self.MARGINS + self.HITBOX_MARGINS >= self.right.x + self.right.width:
				x = start_x
				y -= char.size + self.HITBOX_MARGINS + self.SPACING + self.HITBOX_MARGINS
				# Check for full page (too close or past edge)
				if y - char.size - self.HITBOX_MARGINS - self.SPACING - self.HITBOX_MARGINS <= self.right.y:
					break

		# Create hitboxes to detect clicks
		self.char_hitboxes = [
			Trigger.from_rect(
				f'{self.ID}|Trigger {char_num}',
				char.x - char.scale,
				char.y - char.scale,
				char.size + 2*char.scale,
				char.size + 2*char.scale,
				scene=notebook,
				anchor=(0, char.size),
				mouse_detection=True,
				on_mouse_trigger_press=self.on_mouse_trigger_press
			)
			for char_num, char in enumerate(self.chars)
		]

	def on_mouse_trigger_press(self, trigger: Trigger, x: int, y: int, MTV: Vec2) -> None:
		print(f'Collision @ {trigger.ID}')
