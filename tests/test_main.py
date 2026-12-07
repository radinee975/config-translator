import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from main import tokenize, Parser

def test_simple_let():
    tokens = tokenize("let x = 10;")
    parser = Parser(tokens)
    result = parser.parse()
    assert result['x'] == 10

def test_array():
    tokens = tokenize("let arr = #(1 2 3);")
    parser = Parser(tokens)
    result = parser.parse()
    assert result['arr'] == [1, 2, 3]

def test_math():
    tokens = tokenize("let a = 5; let b = $(a 2 +);")
    parser = Parser(tokens)
    result = parser.parse()
    assert result['b'] == 7

def test_string():
    tokens = tokenize("let s = 'hello';")
    parser = Parser(tokens)
    result = parser.parse()
    assert result['s'] == 'hello'

if __name__ == '__main__':
    test_simple_let()
    test_array()
    test_math()
    test_string()
    print("All tests passed!")