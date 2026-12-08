import sys
import os
import importlib.util

# Подгружаем main.py
file_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src', 'main.py'))
spec = importlib.util.spec_from_file_location("main", file_path)
main_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_module)

Lark = main_module.Lark
grammar = main_module.grammar
TreeToDict = main_module.TreeToDict

def parse_text(text):
    parser = Lark(grammar, parser='lalr', start='start')
    tree = parser.parse(text)
    return TreeToDict().transform(tree)

def test_simple_let():
    text = "let x = 10;"
    result = parse_text(text)
    assert result['x'] == 10

def test_array():
    text = "let arr = #( 1 2 3 );"
    result = parse_text(text)
    assert result['arr'] == [1, 2, 3]

def test_string():
    text = "let s = 'hello';"
    result = parse_text(text)
    assert result['s'] == 'hello'

def test_table():
    text = "let t = table({ a = 1, b = 2 });"
    result = parse_text(text)
    assert result['t'] == {'a': 1, 'b': 2}

if __name__ == '__main__':
    test_simple_let()
    test_array()
    test_string()
    test_table()
    print("All tests passed!")
