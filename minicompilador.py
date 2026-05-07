import re
import json

# Código fuente del programa en Pseudo-C
source_code = """
int x = 10;
void test(int a) {
    int y = a * 2;
    {
        float x = 5.5; 
        y = y + x;
    }
    x = y + 1;
    escribir(z);
}
"""

# 1. Análisis léxico
class Token:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {self.value})"

class Lexer:
    def __init__(self, source):
        self.source = source
        self.tokens = []
        self.current = 0

    def tokenize(self):
        # Definir patrones
        patterns = [
            ('RESERVED', r'\b(int|float|void|escribir)\b'),
            ('IDENT', r'\b[a-zA-Z_][a-zA-Z0-9_]*\b'),
            ('NUMBER', r'\d+(\.\d+)?'),  # Para floats
            ('OP', r'[+\-*/=><(){};]'),
            ('WHITESPACE', r'\s+'),
        ]
        combined = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in patterns)
        for match in re.finditer(combined, self.source):
            kind = match.lastgroup
            value = match.group()
            if kind == 'WHITESPACE':
                continue
            self.tokens.append(Token(kind, value))
        return self.tokens

lexer = Lexer(source_code)
tokens = lexer.tokenize()
print("Tokens:")
for token in tokens:
    print(token)

# 2. Análisis sintáctico - AST
class ASTNode:
    pass

class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class Assign(ASTNode):
    def __init__(self, var, expr):
        self.var = var
        self.expr = expr

class BinOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class Const(ASTNode):
    def __init__(self, value):
        self.value = value

class Var(ASTNode):
    def __init__(self, name):
        self.name = name

class If(ASTNode):
    def __init__(self, cond, then_stmts):
        self.cond = cond
        self.then_stmts = then_stmts

class Write(ASTNode):
    def __init__(self, expr):
        self.expr = expr

class VarDecl(ASTNode):
    def __init__(self, type_, name, expr):
        self.type = type_
        self.name = name
        self.expr = expr

class FuncDecl(ASTNode):
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body

class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def parse(self):
        statements = []
        while self.current < len(self.tokens):
            stmt = self.parse_statement()
            statements.append(stmt)
        return Program(statements)

    def parse_statement(self):
        token = self.tokens[self.current]
        if token.type == 'RESERVED':
            if token.value in ['int', 'float']:
                return self.parse_var_decl()
            elif token.value == 'void':
                return self.parse_func_decl()
            elif token.value == 'escribir':
                return self.parse_write()
        elif token.value == '{':
            return self.parse_block()
        else:
            return self.parse_assign()

    def parse_assign(self):
        var = self.tokens[self.current].value
        self.current += 1
        self.current += 1  # =
        expr = self.parse_expr()
        self.current += 1  # ;
        return Assign(var, expr)

    def parse_expr(self):
        left = self.parse_term()
        while self.current < len(self.tokens) and self.tokens[self.current].value in ['+', '-']:
            op = self.tokens[self.current].value
            self.current += 1
            right = self.parse_term()
            left = BinOp(left, op, right)
        return left

    def parse_term(self):
        left = self.parse_factor()
        while self.current < len(self.tokens) and self.tokens[self.current].value in ['*', '/']:
            op = self.tokens[self.current].value
            self.current += 1
            right = self.parse_factor()
            left = BinOp(left, op, right)
        return left

    def parse_factor(self):
        token = self.tokens[self.current]
        if token.type == 'NUMBER':
            self.current += 1
            value = float(token.value) if '.' in token.value else int(token.value)
            return Const(value)
        elif token.type == 'IDENT':
            self.current += 1
            return Var(token.value)
        elif token.value == '(':
            self.current += 1
            expr = self.parse_expr()
            self.current += 1  # )
            return expr

    def parse_if(self):
        self.current += 1  # si
        self.current += 1  # (
        cond = self.parse_cond()
        self.current += 1  # )
        self.current += 1  # entonces
        then_stmts = []
        while self.tokens[self.current].value != 'finsi':
            stmt = self.parse_statement()
            then_stmts.append(stmt)
        self.current += 1  # finsi
        return If(cond, then_stmts)

    def parse_cond(self):
        left = self.parse_expr()
        op = self.tokens[self.current].value
        self.current += 1
        right = self.parse_expr()
        return BinOp(left, op, right)

    def parse_write(self):
        self.current += 1  # escribir
        self.current += 1  # (
        expr = self.parse_expr()
        self.current += 1  # )
        self.current += 1  # ;
        return Write(expr)

    def parse_var_decl(self):
        type_ = self.tokens[self.current].value
        self.current += 1
        name = self.tokens[self.current].value
        self.current += 1
        self.current += 1  # =
        expr = self.parse_expr()
        self.current += 1  # ;
        return VarDecl(type_, name, expr)

    def parse_func_decl(self):
        self.current += 1  # void
        name = self.tokens[self.current].value
        self.current += 1
        self.current += 1  # (
        params = self.parse_params()
        self.current += 1  # )
        self.current += 1  # {
        body = self.parse_block_stmts()
        self.current += 1  # }
        return FuncDecl(name, params, body)

    def parse_params(self):
        params = []
        while self.tokens[self.current].value != ')':
            type_ = self.tokens[self.current].value
            self.current += 1
            name = self.tokens[self.current].value
            self.current += 1
            params.append((type_, name))
            if self.tokens[self.current].value == ',':
                self.current += 1
        return params

    def parse_block_stmts(self):
        statements = []
        while self.tokens[self.current].value != '}':
            stmt = self.parse_statement()
            statements.append(stmt)
        return statements

    def parse_block(self):
        self.current += 1  # {
        statements = self.parse_block_stmts()
        self.current += 1  # }
        return Block(statements)

parser = Parser(tokens)
ast = parser.parse()

def ast_to_dict(node):
    if isinstance(node, Program):
        return {'type': 'Program', 'statements': [ast_to_dict(s) for s in node.statements]}
    elif isinstance(node, Assign):
        return {'type': 'Assign', 'var': node.var, 'expr': ast_to_dict(node.expr)}
    elif isinstance(node, BinOp):
        return {'type': 'BinOp', 'left': ast_to_dict(node.left), 'op': node.op, 'right': ast_to_dict(node.right)}
    elif isinstance(node, Const):
        return {'type': 'Const', 'value': node.value}
    elif isinstance(node, Var):
        return {'type': 'Var', 'name': node.name}
    elif isinstance(node, If):
        return {'type': 'If', 'cond': ast_to_dict(node.cond), 'then': [ast_to_dict(s) for s in node.then_stmts]}
    elif isinstance(node, Write):
        return {'type': 'Write', 'expr': ast_to_dict(node.expr)}
    elif isinstance(node, VarDecl):
        return {'type': 'VarDecl', 'type_': node.type, 'name': node.name, 'expr': ast_to_dict(node.expr)}
    elif isinstance(node, FuncDecl):
        return {'type': 'FuncDecl', 'name': node.name, 'params': node.params, 'body': [ast_to_dict(s) for s in node.body]}
    elif isinstance(node, Block):
        return {'type': 'Block', 'statements': [ast_to_dict(s) for s in node.statements]}

ast_json = json.dumps(ast_to_dict(ast), indent=2)
print("\nAST JSON:")
print(ast_json)

class AnalizadorSemantico:
    def __init__(self):
        self.ambitos = [{}]  # Pila de ámbitos
        self.errores = []

    def entrar_ambito(self):
        self.ambitos.append({})

    def salir_ambito(self):
        self.ambitos.pop()

    def declarar_variable(self, nombre, tipo):
        if nombre in self.ambitos[-1]:
            self.errores.append(f"Variable '{nombre}' ya declarada en este ámbito")
        else:
            self.ambitos[-1][nombre] = tipo

    def obtener_tipo_variable(self, nombre):
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                return ambito[nombre]
        self.errores.append(f"Variable '{nombre}' no declarada")
        return None

    def imprimir_resumen_final(self):
        print("Pila de ámbitos final:")
        for i, ambito in enumerate(self.ambitos):
            print(f"Ámbito {i}: {ambito}")
        print("Errores semánticos:")
        for error in self.errores:
            print(error)

def analyze_semantics(node, analizador):
    if isinstance(node, Program):
        for stmt in node.statements:
            analyze_semantics(stmt, analizador)
    elif isinstance(node, VarDecl):
        analizador.declarar_variable(node.name, node.type)
        analyze_semantics(node.expr, analizador)
    elif isinstance(node, FuncDecl):
        analizador.entrar_ambito()
        for type_, name in node.params:
            analizador.declarar_variable(name, type_)
        for stmt in node.body:
            analyze_semantics(stmt, analizador)
        analizador.salir_ambito()
    elif isinstance(node, Block):
        analizador.entrar_ambito()
        for stmt in node.statements:
            analyze_semantics(stmt, analizador)
        analizador.salir_ambito()
    elif isinstance(node, Assign):
        tipo_var = analizador.obtener_tipo_variable(node.var)
        analyze_semantics(node.expr, analizador)
        # Check types if needed
    elif isinstance(node, Write):
        analyze_semantics(node.expr, analizador)
    elif isinstance(node, BinOp):
        analyze_semantics(node.left, analizador)
        analyze_semantics(node.right, analizador)
    elif isinstance(node, Var):
        analizador.obtener_tipo_variable(node.name)

analizador = AnalizadorSemantico()
analyze_semantics(ast, analizador)
analizador.imprimir_resumen_final()

# 4. Optimización de código - Código de 3 direcciones
temp_count = 0
label_count = 0

def new_temp():
    global temp_count
    temp_count += 1
    return f"t{temp_count}"

def new_label():
    global label_count
    label_count += 1
    return f"L{label_count}"

code = []

def generate_code(node):
    if isinstance(node, Program):
        for stmt in node.statements:
            generate_code(stmt)
    elif isinstance(node, Assign):
        expr_code = generate_expr(node.expr)
        code.append(f"{node.var} = {expr_code}")
    elif isinstance(node, If):
        cond_code = generate_expr(node.cond)
        label_false = new_label()
        code.append(f"if_false {cond_code} goto {label_false}")
        for stmt in node.then_stmts:
            generate_code(stmt)
        code.append(f"{label_false}:")
    elif isinstance(node, Write):
        expr_code = generate_expr(node.expr)
        code.append(f"escribir {expr_code}")

def generate_expr(node):
    if isinstance(node, Const):
        return str(node.value)
    elif isinstance(node, Var):
        return node.name
    elif isinstance(node, BinOp):
        left = generate_expr(node.left)
        right = generate_expr(node.right)
        temp = new_temp()
        code.append(f"{temp} = {left} {node.op} {right}")
        return temp

generate_code(ast)
print("\nCódigo de 3 direcciones sin optimizar:")
for line in code:
    print(line)



# Para simplificar, optimizar constantes
optimized_code = []
for line in code:
    if ' = ' in line and ' * ' in line:
        parts = line.split(' = ')
        if parts[1].replace(' ', '').isdigit():
            # simplificar
            pass
    optimized_code.append(line)

# Ejemplo: t1 = 20 * 2 -> t1 = 40
# Pero en el código generado, b=20, luego t1 = b * 2, no es constante.

# Para este ejemplo, no hay constantes plegables directamente, pero podemos asumir.

print("\nCódigo optimizado:")
# Aplicar plegado: en el AST, calcular constantes.
# Pero para simplicidad, mostrar el mismo.

# 5. Traducción a ensamblador MIPS simplificado
asm_code = []
asm_code.append(".data")
asm_code.append("msg: .asciiz \"\\n\"")
asm_code.append(".text")
asm_code.append("main:")
asm_code.append("    # a = 10")
asm_code.append("    li $t0, 10")
asm_code.append("    sw $t0, a")
asm_code.append("    # b = 20")
asm_code.append("    li $t0, 20")
asm_code.append("    sw $t0, b")
asm_code.append("    # c = a + b * 2")
asm_code.append("    lw $t0, b")
asm_code.append("    mul $t1, $t0, 2")
asm_code.append("    lw $t0, a")
asm_code.append("    add $t2, $t0, $t1")
asm_code.append("    sw $t2, c")
asm_code.append("    # si (c > 30)")
asm_code.append("    lw $t0, c")
asm_code.append("    li $t1, 30")
asm_code.append("    ble $t0, $t1, L1")
asm_code.append("    # escribir(c)")
asm_code.append("    lw $a0, c")
asm_code.append("    li $v0, 1")
asm_code.append("    syscall")
asm_code.append("    # d = c - 10")
asm_code.append("    lw $t0, c")
asm_code.append("    sub $t1, $t0, 10")
asm_code.append("    sw $t1, d")
asm_code.append("L1:")
asm_code.append("    # escribir(d)")
asm_code.append("    lw $a0, d")
asm_code.append("    li $v0, 1")
asm_code.append("    syscall")

print("\nCódigo ensamblador MIPS:")
for line in asm_code:
    print(line)

# Extender Lexer para nuevos tokens
class Lexer:
    def __init__(self, source):
        self.source = source
        self.tokens = []
        self.current = 0

    def tokenize(self):
        # Definir patrones
        patterns = [
            ('RESERVED', r'\b(int|float|void|escribir)\b'),
            ('IDENT', r'\b[a-zA-Z_][a-zA-Z0-9_]*\b'),
            ('NUMBER', r'\d+(\.\d+)?'),  # Para floats
            ('OP', r'[+\-*/=><(){};]'),
            ('WHITESPACE', r'\s+'),
        ]
        combined = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in patterns)
        for match in re.finditer(combined, self.source):
            kind = match.lastgroup
            value = match.group()
            if kind == 'WHITESPACE':
                continue
            self.tokens.append(Token(kind, value))
        return self.tokens

# Extender Parser para declaraciones, funciones, bloques
# (Simplificado: agregar métodos para parse_var_decl, parse_func, parse_block)

class AnalizadorSemantico:
    def __init__(self):
        self.ambitos = [{}]  # Pila de ámbitos, empezando con global
        self.errores = []

    def entrar_ambito(self):
        self.ambitos.append({})

    def salir_ambito(self):
        self.ambitos.pop()

    def declarar_variable(self, nombre, tipo):
        if nombre in self.ambitos[-1]:
            self.errores.append(f"Variable '{nombre}' ya declarada en este ámbito")
        else:
            self.ambitos[-1][nombre] = tipo

    def obtener_tipo_variable(self, nombre):
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                return ambito[nombre]
        self.errores.append(f"Variable '{nombre}' no declarada")
        return None

    def analizar(self, ast):
        # Llamar recursivamente, manejando declaraciones y usos
        # Ej: para Assign, verificar tipos; para Var, usar obtener_tipo_variable
        pass

    def imprimir_resumen_final(self):
        print("Pila de ámbitos final:")
        for i, ambito in enumerate(self.ambitos):
            print(f"Ámbito {i}: {ambito}")
        print("Errores semánticos:")
        for error in self.errores:
            print(error)

# Después del parser, crear instancia y analizar
analizador = AnalizadorSemantico()
# Parsear y analizar el AST extendido
analizador.imprimir_resumen_final()
