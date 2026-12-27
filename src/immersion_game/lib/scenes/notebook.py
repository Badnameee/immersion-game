from __future__ import annotations

import functools
from collections.abc import Generator

from pyglet.math import Vec2
from pyglet.window import key
from pyglet_gamemaker import DefaultResources, Scene, Window
from pyglet_gamemaker.collision import Rect, Trigger
from pyglet_gamemaker.gui import Entry, Text, TextButton

from .. import colors, resource_manager
from ..character import Character


class Notebook(Scene):
	"""The user notebook for marking down meanings."""

	BG_MARGINS = 10  # px
	CHAR_SCALE = 5
	CHAR_INSPECTOR_SCALE = CHAR_SCALE * 3
	PAGE_BUTTON_SPACING = 0.1
	PAGE_BUTTON_Y = '0.1'

	bg: Rect
	inspector: NotebookInspector
	pages: list[NotebookPage]
	origin_scene: str
	"""The scene that the notebook was opened from.
	Used to return back to it when closing.
	"""

	_page_num: int = 0
	_focused_char: Character | None = None

	def initialize(self) -> None:  # noqa: D102
		self.bg = Rect(
			'Notebook|BG',
			0,
			0,
			self.window.width,
			self.window.height,
			colors.MANILA,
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
			font_info=resource_manager.assets.font_info,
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

	def _on_char_press(self, trigger: Trigger, x: int, y: int, MTV: Vec2) -> None:
		"""Focus the selected character. Event that runs when a character is clicked on."""
		# Parse ID to get char of trigger
		char_num = int(trigger.ID.rpartition(' ')[2])

		char = self.pages[self._page_num].chars[char_num]
		if char != self._focused_char:
			self.inspector.focus(char)

	def attempt_change_translation(self, entry: Entry, text: str) -> None:
		"""Attempt to change the translation of an object. Event handler when user submits new translation."""
		#* Validate text
		# Empty
		if not text:
			return
		# Illegal characters
		if not text.isalnum():
			return
		# No change
		if text == resource_manager.assets.character_manager.get_user_translate(
			self.inspector.ref_char  # type: ignore[arg-type]
		):
			return

		# Success
		resource_manager.assets.character_manager.set_user_translate(
			self.inspector.ref_char,  # type: ignore[arg-type]
			text,
		)
		self.inspector.update_translation()

	def next_page(self, text_button: TextButton) -> None:
		"""Attempt to go to the next page. Event handler for next page button."""
		if self._page_num != len(self.pages) - 1:
			self.page_num = self._page_num + 1

	def prev_page(self, text_button: TextButton) -> None:
		"""Attempt to go to the previous page. Event handler for prev page button."""
		if self._page_num != 0:
			self.page_num = self._page_num - 1

	def on_key_press(self, symbol: int, modifiers: int) -> bool:  # noqa: D102
		# For some reason the dumb pyglet entry allows all text to pass through
		if self.inspector.translation_entry.focus:
			return True

		if symbol == key.N:
			self.change_scene(self.origin_scene, update_translations=True)
			return True
		return False

	def enable(self, origin_scene: str, update_translations: bool = False) -> None:  # noqa: D102
		self.origin_scene = origin_scene
		self.window.push_handlers(self.on_key_press)

	def disable(self) -> None:  # noqa: D102
		self.window.remove_handlers(self.on_key_press)

	@property
	def page_num(self) -> int:
		"""The page number currently on."""
		return self._page_num

	@page_num.setter
	def page_num(self, page: int) -> None:
		self.pages[self._page_num].disable()
		self.pages[self._page_num].hide()
		self._page_num = page
		self.pages[self._page_num].show()
		self.pages[self._page_num].enable()


class NotebookPage:
	"""A single page of the notebook. Mainly used as a namespace for all the sprites.

	Events are left to notebook to handle.
	"""

	BG_MARGINS = Notebook.BG_MARGINS
	MARGINS = 25
	HITBOX_MARGINS = Notebook.CHAR_SCALE
	SPACING = HITBOX_MARGINS * 3

	ID: str
	"""Unique ID"""
	page_num: int
	window: Window
	right: Rect
	"""The actual notebook page sprite (on right side)"""
	chars: list[Character]
	char_hitboxes: list[Trigger]
	is_last_page: bool = False

	def __init__(
		self,
		notebook: Notebook,
		page_num: int,
		chars: Generator[str, None, None],
		scale: float,
	) -> None:
		"""Create a page in a notebook.

		Args:
			notebook (Notebook):
				The notebook this page is a part of
			page_num (int):
				The page number
			chars (Generator[str, None, None]):
				The iterator with the characters the notebook contains.
				Use the same iterator when creating all pages.
			scale (float):
				The scale of the notebook characters
		"""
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
				on_mouse_trigger_press=notebook._on_char_press,
			)
			for char_num, char in enumerate(self.chars)
		]

	def enable(self) -> None:  # noqa: D102
		for hitbox in self.char_hitboxes:
			hitbox.enable()

	def disable(self) -> None:  # noqa: D102
		for hitbox in self.char_hitboxes:
			hitbox.disable()

	def show(self) -> None:  # noqa: D102
		for char in self.chars:
			char.visible = True

	def hide(self) -> None:  # noqa: D102
		for char in self.chars:
			char.visible = False


class NotebookInspector:
	"""The inspector / focus menu on the left side of a notebook. Mainly used as a namespace for all the sprites.

	Events are left to notebook to handle.
	"""

	BG_MARGINS = Notebook.BG_MARGINS

	X_POS = '.25'
	CHAR_Y = '.7'
	TRANSLATION_ENTRY_Y = '.25'
	TRANSLATION_Y = '.4'

	ID: str
	"""Unique ID"""
	scale: float
	left: Rect
	"""The actual notebook page sprite (on left side)"""
	ref_char: Character | None
	char_sprite: Character
	"""The enlarged character to show what is being inspected"""
	translation_entry: Entry
	"""The entry to type in a new translation"""
	translation: Text
	"""The text that shows current translation"""

	def __init__(
		self,
		notebook: Notebook,
		scale: float,
	) -> None:
		"""Create a notebook inspector.

		Args:
			notebook (Notebook):
				The notebook it is a part of
			scale (float):
				The scale of everything
		"""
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
			float(self.X_POS) * notebook.window.width,
			float(self.CHAR_Y) * notebook.window.height,
			scale,
			('.5', '.5'),
			notebook,
		)
		self.translation_entry = Entry(
			f'{self.ID}|Translation Entry',
			'New Translation:',  # original text will be user trans
			self.X_POS,
			self.TRANSLATION_ENTRY_Y,
			0.3 * notebook.window.width,
			scene=notebook,
			anchor=('.5', '.5'),
			font_info=(
				resource_manager.assets.font_info[0],
				resource_manager.assets.font_info[1] * scale * 1 / 4,  # type: ignore[arg-type]
			),
			color=colors.MANILA,
			on_submit=notebook.attempt_change_translation,
		)
		self.translation_entry._outline.group.visible = False  # type: ignore[union-attr]
		self.translation_entry._layout.group.visible = False  # type: ignore[union-attr]
		self.translation_entry.disable()
		self.translation = Text(
			f'{self.ID}|Translation',
			'',
			self.X_POS,
			self.TRANSLATION_Y,
			colors.BLACK,
			scene=notebook,
			anchor=('.5', '.5'),
			font_info=(
				resource_manager.assets.font_info[0],
				resource_manager.assets.font_info[1] * scale * 1 / 3,  # type: ignore[arg-type]
			),
		)

	def focus(self, char: Character) -> None:
		"""Focus (start inspection and display info) on the given character."""
		self.ref_char = char
		self.char_sprite.char = char.char
		self.translation_entry.enable()
		self.update_translation()

	def update_translation(self) -> None:
		"""Refresh translations using updated user translation data."""
		self.translation_entry.reset(pos=False, anchor=False, scale=False, font=False)
		self.translation_entry._outline.group.visible = True  # type: ignore[union-attr]
		self.translation_entry._layout.group.visible = True  # type: ignore[union-attr]

		self.translation.text = (
			resource_manager.assets.character_manager.get_user_translate(self.ref_char) # type: ignore[arg-type]
		)
