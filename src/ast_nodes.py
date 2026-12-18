"""Узлы абстрактного синтаксического дерева и исключения транслятора."""

from dataclasses import dataclass
from typing import List, Union


class ConfigSyntaxError(Exception):
    """Исключение, возникающее при синтаксической ошибке входного текста."""


class ConfigSemanticError(Exception):
    """Исключение, возникающее при ошибке вычисления констант."""


@dataclass(frozen=True)
class NumberNode:
    """Узел числового литерала."""

    value: float


@dataclass(frozen=True)
class ConstRefNode:
    """Узел ссылки на константу вида ^{имя}."""

    name: str


@dataclass(frozen=True)
class ArrayNode:
    """Узел массива вида '( значение ... )."""

    items: List["ValueNode"]


ValueNode = Union[NumberNode, ConstRefNode, ArrayNode]


@dataclass(frozen=True)
class VarDeclNode:
    """Узел объявления константы вида var имя значение;."""

    name: str
    value: ValueNode
