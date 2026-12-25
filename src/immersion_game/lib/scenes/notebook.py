from __future__ import annotations

import functools
from collections.abc import Generator
from typing import Any

from pyglet.math import Vec2
from pyglet_gamemaker import DefaultResources, Scene, colors
from pyglet_gamemaker.collision import Rect, Trigger
from pyglet_gamemaker.gui import TextButton

from .. import resource_manager
from ..character import Character


class Notebook(Scene):
	BG_MARGINS = 10  # px
	CHAR_SCALE = 5
	CHAR_INSPECTOR_SCALE = CHAR_SCALE * 3

	PAGE_BUTTON_SPACING = 0.1
	PAGE_BUTTON_Y = '0.1'

	_page_num: int = 0
	_focused_char: Character | None = None

	def initialize(self) -> None:
		self.bg = Rect(
			'Notebook|BG',
			0,
			0,
			self.window.width,
			self.window.height,
			(231, 201, 169),
			scene=self,
			group=self.bg_group,
		)

		# Create char info (left side)
		self.inspector = NotebookInspector(self, self.CHAR_INSPECTOR_SCALE)

		# Button preset
		PageButton = functools.partial(
			TextButton,
			image_sheet=DefaultResources.circle_button,
			y=self.PAGE_BUTTON_Y,
			scene=self,
			button_anchor=('.5', '.5'),
			font_info=(
				resource_manager.assets.font,
				resource_manager.assets.default_font_size,
			),
			hover_enlarge=2,
		)

		# Create buttons
		self.prev_page_button = PageButton(
			'Notebook|Prev Page',
			text='<',
			x=str(3 / 4 - self.PAGE_BUTTON_SPACING / 2),
			on_full_click=self.prev_page,
		)
		self.next_page_button = PageButton(
			'Notebook|Next Page',
			text='>',
			x=str(3 / 4 + self.PAGE_BUTTON_SPACING / 2),
			on_full_click=self.next_page,
		)
		self.prev_page_button.scale = self.next_page_button.scale = 5

		all_chars = (
			char for char in resource_manager.assets.character_manager.all_chars
		)

		# Create pages
		self.pages = []
		page = None
		while not page or not page.is_last_page:
			page = NotebookPage(
				self,
				len(self.pages),
				all_chars,
				self.CHAR_SCALE,
			)
			page.disable()
			page.hide()
			self.pages.append(page)

		self.page_num = 0

		self.focused_char = None

	def next_page(self, text_button: TextButton) -> None:
		if self._page_num != len(self.pages) - 1:
			self.page_num = self._page_num + 1

	def prev_page(self, text_button: TextButton) -> None:
		if self._page_num != 0:
			self.page_num = self._page_num - 1

	def enable(self, *args: Any, **kwargs: Any) -> None: ...
	def disable(self) -> None: ...

	@property
	def page_num(self) -> int:
		return self._page_num

	@page_num.setter
	def page_num(self, page: int) -> None:
		self.pages[self._page_num].disable()
		self.pages[self._page_num].hide()
		self._page_num = page
		self.pages[self._page_num].show()
		self.pages[self._page_num].enable()

	def on_char_press(self, trigger: Trigger, x: int, y: int, MTV: Vec2) -> None:
		# Parse ID to get char of trigger
		char_num = int(trigger.ID.rpartition(' ')[2])
		
		char = self.pages[self._page_num].chars[char_num]
		if char != self._focused_char:
			self.inspector.focus(char)


class NotebookPage:
	BG_MARGINS = Notebook.BG_MARGINS
	MARGINS = 25
	HITBOX_MARGINS = Notebook.CHAR_SCALE
	SPACING = HITBOX_MARGINS * 3

	chars: list[Character]
	is_last_page: bool = False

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
			if x + char.size + self.HITBOX_MARGINS + self.MARGINS + self.HITBOX_MARGINS >= self.right.x + self.right.width:  # fmt: skip
				x = start_x
				y -= char.size + self.HITBOX_MARGINS + self.SPACING + self.HITBOX_MARGINS  # fmt: skip
				# Check for full page (too close or past edge)
				if y - char.size - self.HITBOX_MARGINS - self.SPACING - self.HITBOX_MARGINS <= self.right.y:  # fmt: skip
					break

		else:
			self.is_last_page = True

		# Create hitboxes to detect clicks
		self.char_hitboxes = [
			Trigger.from_rect(
				f'{self.ID}|Trigger {char_num}',
				char.x - char.scale,
				char.y - char.scale,
				char.size + 2 * char.scale,
				char.size + 2 * char.scale,
				scene=notebook,
				anchor=(0, char.size),
				mouse_detection=True,
				on_mouse_trigger_press=notebook.on_char_press,
			)
			for char_num, char in enumerate(self.chars)
		]

	def enable(self) -> None:
		for hitbox in self.char_hitboxes:
			hitbox.enable()

	def disable(self) -> None:
		for hitbox in self.char_hitboxes:
			hitbox.disable()

	def show(self) -> None:
		for char in self.chars:
			char.visible = True

	def hide(self) -> None:
		for char in self.chars:
			char.visible = False


class NotebookInspector:
	BG_MARGINS = Notebook.BG_MARGINS

	CHAR_POS = '.25', '.7'

	def __init__(
		self,
		notebook: Notebook,
		scale: float,
	) -> None:
		self.ID = 'Notebook|Notebook Inspector'
		self.scale = scale

		# Create left page
		self.left = Rect(
			'Notebook|Left',
			self.BG_MARGINS,
			self.BG_MARGINS,
			notebook.window.width / 2 - self.BG_MARGINS * 3 / 2,
			notebook.window.height - self.BG_MARGINS * 2,
			colors.WHITE,
			scene=notebook,
			group=notebook.UI_bg_group,
			auto_collide=False,
		)

		# Placeholder ui to be filled once char focused
		self.ref_char = None
		self.char_sprite = Character(
			f'{self.ID}|Char',
			'',
			float(self.CHAR_POS[0]) * notebook.window.width,
			float(self.CHAR_POS[1]) * notebook.window.height,
			scale,
			('.5', '.5'),
			notebook,
		)

	def focus(self, char: Character) -> None:
		self.ref_char = char
		self.char_sprite.char = char.char
		print(char.char)