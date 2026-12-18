"""Синтаксический анализатор учебного конфигурационного языка на pyparsing."""

import re
from typing import List, Union

from pyparsing import (
    Forward,
    Group,
    Keyword,
    ParseException,
    ParseResults,
    ParserElement,
    Regex,
    Suppress,
    ZeroOrMore,
)

from ast_nodes import (
    ArrayNode,
    ConfigSyntaxError,
    ConstRefNode,
    NumberNode,
    ValueNode,
    VarDeclNode,
)

StatementNode = Union[VarDeclNode, ValueNode]

FIRST_TOKEN_INDEX = 0
SECOND_TOKEN_INDEX = 1


def _to_number(tokens: ParseResults) -> NumberNode:
    """Преобразует распознанный числовой токен в узел NumberNode."""
    return NumberNode(float(tokens[FIRST_TOKEN_INDEX]))


def _to_const_ref(tokens: ParseResults) -> ConstRefNode:
    """Преобразует распознанную ссылку на константу в узел ConstRefNode."""
    return ConstRefNode(str(tokens[FIRST_TOKEN_INDEX]))


def _to_array(tokens: ParseResults) -> ArrayNode:
    """Преобразует распознанный массив в узел ArrayNode."""
    items = list(tokens[FIRST_TOKEN_INDEX])
    return ArrayNode(items=items)


def _to_var_decl(tokens: ParseResults) -> VarDeclNode:
    """Преобразует распознанное объявление константы в узел VarDeclNode."""
    pair = tokens[FIRST_TOKEN_INDEX]
    return VarDeclNode(
        name=str(pair[FIRST_TOKEN_INDEX]),
        value=pair[SECOND_TOKEN_INDEX],
    )


def build_grammar() -> ParserElement:
    """Строит грамматику учебного конфигурационного языка (Вариант 14)."""
    comment = Regex(r"#\[.*?\]#", flags=re.DOTALL)
    number = Regex(r"(?<![\w.])\d*\.\d+(?![\w.])").set_parse_action(
        _to_number
    )
    name = ~Keyword("var") + Regex(r"[_a-z]+(?![A-Za-z0-9_])")

    value = Forward()
    const_ref = (
        Suppress("^{") + name + Suppress("}")
    ).set_parse_action(_to_const_ref)
    array = Group(
        Suppress("'(") + ZeroOrMore(value) + Suppress(")")
    ).set_parse_action(_to_array)

    value <<= number | const_ref | array

    var_decl = Group(
        Suppress(Keyword("var")) + name + value + Suppress(";")
    ).set_parse_action(_to_var_decl)

    program = ZeroOrMore(var_decl | value)
    program.ignore(comment)
    return program


_GRAMMAR = build_grammar()


def parse_config(text: str) -> List[StatementNode]:
    """Разбирает исходный текст конфигурации в список узлов AST."""
    try:
        parsed = _GRAMMAR.parse_string(text, parse_all=True)
    except ParseException as err:
        msg = (
            f"Синтаксическая ошибка (строка {err.lineno}, "
            f"столбец {err.col}): {err.msg}"
        )
        raise ConfigSyntaxError(msg) from err
    return list(parsed)
