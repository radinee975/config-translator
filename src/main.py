import sys
import os
import re
import argparse

def tokenize(text):
    """Лексический анализатор."""
    text = re.sub(r'\|\|.*', '', text)
    pattern = r"(#\(|\$\(|table|let|[+-]?\d+|'[^']*'|[a-zA-Zа-яА-Я_][a-zA-Zа-яА-Я0-9_]*|[=;,()+{}-])"
    return re.findall(pattern, text)

class Parser:
    """Синтаксический анализатор."""
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.vars = {}

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        token = self.peek()
        if expected and token != expected:
            print(f'Error: expected {expected}, got {token}')
            sys.exit(1)
        self.pos += 1
        return token

    def parse(self):
        result = {}
        while self.peek() is not None:
            if self.peek() == 'let':
                self.consume('let')
                name = self.consume()
                self.consume('=')
                value = self.parse_value()
                self.consume(';')
                result[name] = value
                self.vars[name] = value
            else:
                print(f'Error: unexpected token {self.peek()}')
                sys.exit(1)
        return result

    def parse_value(self):
        token = self.peek()
        if token == '#(':
            return self.parse_array()
        elif token == 'table':
            return self.parse_table()
        elif token == '$(':
            return self.parse_math()
        elif token.startswith("'") and token.endswith("'"):
            self.consume()
            return token[1:-1]
        elif re.match(r'[+-]?\d+', token):
            self.consume()
            return int(token)
        elif token in self.vars:
            self.consume()
            return self.vars[token]
        else:
            print(f'Error: unknown value {token}')
            sys.exit(1)

    def parse_array(self):
        self.consume('#(')
        arr = []
        while self.peek() != ')':
            arr.append(self.parse_value())
        self.consume(')')
        return arr

    def parse_table(self):
        self.consume('table')
        self.consume('(')
        self.consume('{')
        table = {}
        while self.peek() != '}':
            key = self.consume()
            self.consume('=')
            value = self.parse_value()
            table[key] = value
            if self.peek() == ',':
                self.consume(',')
        self.consume('}')
        self.consume(')')
        return table

    def parse_math(self):
        self.consume('$(')
        stack = []
        while self.peek() != ')':
            token = self.consume()
            if token in self.vars:
                stack.append(self.vars[token])
            elif re.match(r'[+-]?\d+', token):
                stack.append(int(token))
            elif token == '+':
                b = stack.pop()
                a = stack.pop()
                stack.append(a + b)
            elif token == '-':
                b = stack.pop()
                a = stack.pop()
                stack.append(a - b)
            elif token == '*':
                b = stack.pop()
                a = stack.pop()
                stack.append(a * b)
        self.consume(')')
        return stack[0]

def generate_toml(data):
    """Генератор TOML."""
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

def main():
    """Точка входа с поддержкой этапов."""
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="Input file")
    parser.add_argument("--stage", type=int, choices=[1, 2, 3], help="Stage to run")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f'Error: file {args.file} not found.')
        sys.exit(1)
        
    with open(args.file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Этап 1: Токенизация
    tokens = tokenize(content)
    if args.stage == 1:
        print('--- Tokens (Stage 1) ---')
        for t in tokens:
            print(t)
        return

    # Этап 2: Парсинг
    p = Parser(tokens)
    data = p.parse()
    if args.stage == 2:
        print('--- Parsed Data (Stage 2) ---')
        print(data)
        return

    # Этап 3: Генерация TOML
    print('--- TOML Output (Stage 3) ---')
    print(generate_toml(data))

if __name__ == '__main__':
    main()
