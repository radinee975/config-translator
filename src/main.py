import sys
import os
import argparse
from lark import Lark, Transformer, v_args

# ============ ГРАММАТИКА ЯЗЫКА (ВАРИАНТ 2) ============
grammar = r"""
    start: statement+
    
    statement: "let" NAME "=" value ";"
    
    ?value: dict
          | array
          | string
          | math
          | NUMBER
    
    dict: "table" "(" "{" pair ("," pair)* "}" ")"
    pair: NAME "=" value
    
    array: "#(" value* ")"
    
    math: "$(" NAME SIGNED_NUMBER "+" ")"
    
    string: STRING
    STRING: /'[^']*'/
    
    NAME: /[A-Z]*/
    NUMBER: /[+-]?\d+/
    SIGNED_NUMBER: /[+-]?\d+/
    
    %import common.WS
    %ignore WS
    %ignore /\\|\\|.*/
"""

# ============ ПРЕОБРАЗОВАТЕЛЬ В СЛОВАРЬ ============
class TreeToDict(Transformer):
    def start(self, items):
        return dict(items)

    def statement(self, items):
        name = str(items[0])
        value = items[1]
        return (name, value)

    def dict(self, items):
        return dict(items)

    def pair(self, items):
        key = str(items[0])
        value = items[1]
        return (key, value)

    def array(self, items):
        return list(items)

    def string(self, items):
        return str(items[0])[1:-1]

    def math(self, items):
        return int(items[1])

    def NUMBER(self, token):
        return int(token)

    def NAME(self, token):
        return str(token)

# ============ ГЕНЕРАТОР TOML ============
def generate_toml(data):
    lines = []
    for key, value in data.items():
        if isinstance(value, int):
            lines.append(f'{key} = {value}')
        elif isinstance(value, str):
            lines.append(f'{key} = "{value}"')
        elif isinstance(value, list):
            val_str = ', '.join(str(v) for v in value)
            lines.append(f'{key} = [{val_str}]')
        elif isinstance(value, dict):
            lines.append(f'[{key}]')
            for k, v in value.items():
                if isinstance(v, str):
                    lines.append(f'{k} = "{v}"')
                else:
                    lines.append(f'{k} = {v}')
            lines.append('')
    return '\n'.join(lines)

# ============ ГЛАВНАЯ ФУНКЦИЯ ============
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="Input file")
    parser.add_argument("--stage", type=int, choices=[1, 2, 3], help="Stage to run")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f'Error: file {args.file} not found.')
        sys.exit(1)
        
    with open(args.file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Инициализируем парсер Lark
    lark_parser = Lark(grammar, parser='lalr', start='start')

    # Этап 1: Вывод дерева разбора
    if args.stage == 1:
        tree = lark_parser.parse(content)
        print('--- Parse Tree (Stage 1) ---')
        print(tree.pretty())
        return

    # Этап 2: Вывод словаря Python
    tree = lark_parser.parse(content)
    data = TreeToDict().transform(tree)
    if args.stage == 2:
        print('--- Parsed Data (Stage 2) ---')
        print(data)
        return

    # Этап 3: Генерация TOML
    print('--- TOML Output (Stage 3) ---')
    print(generate_toml(data))

if __name__ == '__main__':
    main()
