from __future__ import annotations

from dataclasses import dataclass, field

from .character_draw_info import CharacterDrawInfo


@dataclass(frozen=True)
class Character:
	char: str

	draw_info: tuple[CharacterDrawInfo] = field(init=False, compare=False)

	def __post_init__(self) -> None: ...

	def __len__(self) -> int:
		return len(self.char)

	def __format__(self, format_spec: str) -> str:
		return self.char.__format__(format_spec)

	def __str__(self) -> str:
		return self.char
