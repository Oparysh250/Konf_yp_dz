"""Транслятор AST учебного конфигурационного языка в формат JSON."""

import copy
import json
from typing import Any, Dict, List

from ast_nodes import (
    ArrayNode,
    ConfigSemanticError,
    ConstRefNode,
    NumberNode,
    ValueNode,
    VarDeclNode,
)
from parser import StatementNode, parse_config

EMPTY_RESULT_COUNT = 0
SINGLE_RESULT_COUNT = 1
JSON_INDENT = 2


def evaluate_value(
    node: ValueNode,
    constants: Dict[str, Any],
) -> Any:
    """Вычисляет значение узла AST с подстановкой объявленных констант."""
    if isinstance(node, NumberNode):
        return node.value
    if isinstance(node, ConstRefNode):
        if node.name not in constants:
            raise ConfigSemanticError(
                f"Неизвестная константа: '{node.name}'"
            )
        return copy.deepcopy(constants[node.name])
    if isinstance(node, ArrayNode):
        return [evaluate_value(item, constants) for item in node.items]
    raise ConfigSemanticError(f"Неподдерживаемый узел AST: {type(node)}")


def evaluate_statements(statements: List[StatementNode]) -> Any:
    """Выполняет объявления констант и собирает итоговые значения."""
    constants: Dict[str, Any] = {}
    results: List[Any] = []

    for stmt in statements:
        if isinstance(stmt, VarDeclNode):
            constants[stmt.name] = evaluate_value(stmt.value, constants)
        else:
            results.append(evaluate_value(stmt, constants))

    if len(results) == EMPTY_RESULT_COUNT:
        return None
    if len(results) == SINGLE_RESULT_COUNT:
        return results[EMPTY_RESULT_COUNT]
    return results


def translate_to_json(source_text: str) -> str:
    """Преобразует текст на конфигурационном языке в строку JSON."""
    statements = parse_config(source_text)
    data = evaluate_statements(statements)
    return json.dumps(data, indent=JSON_INDENT, ensure_ascii=False)
