"""Инструмент командной строки для трансляции конфигураций в JSON."""

import argparse
import sys
from typing import List, Optional

from ast_nodes import ConfigSemanticError, ConfigSyntaxError
from translator import translate_to_json

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def build_arg_parser() -> argparse.ArgumentParser:
    """Создает парсер аргументов командной строки."""
    return argparse.ArgumentParser(
        description=(
            "Транслятор учебного конфигурационного языка (Вариант 14). "
            "Читает текст из stdin и выводит JSON в stdout."
        )
    )


def main(argv: Optional[List[str]] = None) -> int:
    """Точка входа CLI-приложения."""
    build_arg_parser().parse_args(argv)
    source_text = sys.stdin.read()
    try:
        json_output = translate_to_json(source_text)
    except (ConfigSyntaxError, ConfigSemanticError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return EXIT_FAILURE
    print(json_output)
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
