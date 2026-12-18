"""Модульные и интеграционные тесты транслятора (Вариант 14)."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "src"))

from ast_nodes import ConfigSemanticError, ConfigSyntaxError
from translator import translate_to_json

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


class TestLanguageConstructs(unittest.TestCase):
    """Тесты всех синтаксических конструкций учебного языка."""

    def test_numbers_formats(self) -> None:
        """Проверка чисел вида \d*\.\d+ (с целой частью и без неё)."""
        data = json.loads(translate_to_json("'( 0.5 .25 123.456 .0 )"))
        self.assertEqual(data, [0.5, 0.25, 123.456, 0.0])

    def test_multiline_comments(self) -> None:
        """Проверка многострочных комментариев #[ ... ]#."""
        source = """
        #[
        Многострочный комментарий
        в начале файла
        ]#
        '( 1.5 #[ комментарий внутри массива ]# 2.5 )
        #[ завершающий комментарий ]#
        """
        data = json.loads(translate_to_json(source))
        self.assertEqual(data, [1.5, 2.5])

    def test_empty_and_nested_arrays(self) -> None:
        """Проверка пустых и глубоко вложенных массивов."""
        source = "'( '() '( 1.0 '( 2.0 '( 3.0 ) ) ) 4.5 )"
        data = json.loads(translate_to_json(source))
        self.assertEqual(data, [[], [1.0, [2.0, [3.0]]], 4.5])

    def test_constants_and_nested_substitution(self) -> None:
        """Проверка объявления и вычисления констант, включая массивы."""
        source = """
        var base_val 10.5;
        var _inner_arr '( ^{base_val} .5 );
        var outer '( ^{_inner_arr} 20.0 );
        '( ^{outer} ^{base_val} )
        """
        data = json.loads(translate_to_json(source))
        self.assertEqual(data, [[[10.5, 0.5], 20.0], 10.5])

    def test_single_number_root(self) -> None:
        """Проверка конфигурации, состоящей из одного числа."""
        data = json.loads(translate_to_json("var pi 3.14; ^{pi}"))
        self.assertEqual(data, 3.14)


class TestErrorHandling(unittest.TestCase):
    """Тесты выявления синтаксических и семантических ошибок."""

    def test_integer_without_dot_raises(self) -> None:
        """Целое число без точки должно вызывать синтаксическую ошибку."""
        with self.assertRaises(ConfigSyntaxError):
            translate_to_json("'( 42 )")

    def test_uppercase_name_raises(self) -> None:
        """Имя с заглавными буквами нарушает [_a-z]+."""
        with self.assertRaises(ConfigSyntaxError):
            translate_to_json("var MyConst 1.0; ^{MyConst}")

    def test_missing_semicolon_raises(self) -> None:
        """Отсутствие точки с запятой в var должно вызывать ошибку."""
        with self.assertRaises(ConfigSyntaxError):
            translate_to_json("var rate 0.5 '( ^{rate} )")

    def test_undefined_constant_raises(self) -> None:
        """Обращение к необъявленной константе вызывает ошибку."""
        with self.assertRaises(ConfigSemanticError):
            translate_to_json("'( ^{unknown_name} )")

    def test_unclosed_comment_raises(self) -> None:
        """Незакрытый комментарий #[ вызывает синтаксическую ошибку."""
        with self.assertRaises(ConfigSyntaxError):
            translate_to_json("#[ незакрытый комментарий '( 1.0 )")


class TestCliAndExamples(unittest.TestCase):
    """Интеграционные тесты CLI (stdin -> stdout) и примеров."""

    def _run_cli(self, input_text: str) -> subprocess.CompletedProcess:
        """Запускает src/cli.py, передавая текст в stdin."""
        return subprocess.run(
            [sys.executable, str(ROOT_DIR / "src/cli.py")],
            input=input_text,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_physics_example(self) -> None:
        """Проверка примера из области вычислительной физики."""
        text = (ROOT_DIR / "examples/physics_simulation.cfg").read_text("utf-8")
        proc = self._run_cli(text)
        self.assertEqual(proc.returncode, EXIT_SUCCESS)
        data = json.loads(proc.stdout)
        self.assertEqual(data[0], 0.016)
        self.assertEqual(data[1], [9.81, 1.62])

    def test_neural_network_example(self) -> None:
        """Проверка примера из области машинного обучения."""
        text = (ROOT_DIR / "examples/neural_network.cfg").read_text("utf-8")
        proc = self._run_cli(text)
        self.assertEqual(proc.returncode, EXIT_SUCCESS)
        data = json.loads(proc.stdout)
        self.assertEqual(data[0], [0.001, 0.25])

    def test_cli_reports_syntax_error(self) -> None:
        """Проверка ненулевого кода возврата и вывода ошибки в stderr."""
        proc = self._run_cli("'( 123 )")
        self.assertEqual(proc.returncode, EXIT_FAILURE)
        self.assertIn("Ошибка:", proc.stderr)


if __name__ == "__main__":
    unittest.main()
