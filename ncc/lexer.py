RESERVED = {
    "bool", "char", "double", "float", "int", "long", "short",
    "signed", "unsigned", "void", "str",
    "struct", "union", "enum", "typedef",

    "const", "static", "extern", "volatile", "restrict", "inline",

    "if", "else", "switch", "case", "default", "for", "while",
    "do", "break", "continue", "return",

    "sizeof", "include", "defer", "new", "true", "false",
}

OPERATORS = [
    "<<=", ">>=", "...",
    "->", "++", "--", "<<", ">>", "<=", ">=", "==", "!=",
    "&&", "||", "+=", "-=", "*=", "/=", "%=", "&=", "^=", "|=",
    "+", "-", "*", "/", "%", "=", "<", ">", "!", "&", "|",
    "^", "~", "?", ":", ".", ",", ";",
    "(", ")", "[", "]", "{", "}",
]

def lex(code):
    tokens = []
    code_len = len(code)
    i = 0
    line = 1
    line_start = 0
    col = 0
    cur = ""

    while i <= code_len:
        ch = code[i] if i < code_len else " "

        if ch.isalnum() or ch == "_" or (ch == "." and cur[:1].isdigit()):
            if cur == "":
                col = i - line_start + 1

            cur += ch
            i += 1
            continue
        else:
            kind = ""
            prefix = ""

            if cur == "f" and (ch == '"' or ch == "'"):
                prefix = "f"
                cur = ""

            if cur in ("true", "false"):
                kind = "BOOL"
            elif cur in RESERVED:
                kind = "KEYWORD"
            elif cur[:1].isalpha() or cur[:1] == "_":
                kind = "IDENT"
            elif cur[:1].isdigit():
                if cur.isdigit():
                    kind = "INT"
                elif cur.count(".") == 1 and cur.replace(".", "").isdigit():
                    kind = "FLOAT"
                else:
                    raise SyntaxError(f"line {line}: bad number {cur!r}")

            if cur != "":
                tokens.append((kind, cur, line, col))
                cur = ""

            if ch == "\n":
                line += 1
                line_start = i + 1

            if code.startswith("//", i):
                while i + 1 < code_len and code[i + 1] != "\n":
                    i += 1

            elif code.startswith("/*", i):
                stack = [(line, i - line_start + 1)]
                i += 2
                while stack:
                    if i >= code_len:
                        start_line, start_col = stack[-1]
                        raise SyntaxError(f"{start_line}:{start_col}: comment not closed")
                    if code.startswith("/*", i):
                        stack.append((line, i - line_start + 1))
                        i += 2
                    elif code.startswith("*/", i):
                        stack.pop()
                        i += 2
                    else:
                        if code[i] == "\n":
                            line += 1
                            line_start = i + 1
                        i += 1
                i -= 1

            elif ch == '"' or ch == "'":
                quote = ch
                col = i - line_start + 1
                text = ""
                i += 1
                while i < code_len and code[i] != quote and code[i] != "\n":
                    if code[i] == "\\" and i + 1 < code_len:
                        text += code[i]
                        i += 1
                    text += code[i]
                    i += 1
                if i >= code_len or code[i] != quote:
                    raise SyntaxError(f"line {line}: string not closed")
                if prefix == "f":
                    tokens.append(("FSTRING", text, line, col - 1))
                else:
                    tokens.append(("STRING", text, line, col))

            elif code.startswith("...", i):
                tokens.append(("OP", "...", line, i - line_start + 1))
                i += 2

            elif ch in OPERATORS:
                op = ch
                col = i - line_start + 1
                while i + 1 < code_len and op + code[i + 1] in OPERATORS:
                    i += 1
                    op += code[i]
                tokens.append(("OP", op, line, col))

            elif ch not in " \t\r\n":
                raise SyntaxError(f"line {line}: unknown char {ch!r}")

        i += 1

    tokens.append(("EOF", "", line, code_len - line_start + 1))
    return tokens
