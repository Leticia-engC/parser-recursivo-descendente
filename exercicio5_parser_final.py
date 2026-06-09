import re

class Token:
    def __init__(self, type, value, position):
        self.type = type
        self.value = value
        self.position = position

    def __repr__(self):
        return f"Token({self.type}, {self.value}, pos={self.position})"

class Lexer:
    TOKEN_SPEC = [
        ('PLUS',   r'\+'),
        ('STAR',   r'\*'),
        ('LPAREN', r'\('),
        ('RPAREN', r'\)'),
        ('ID',     r'[a-zA-Z_][a-zA-Z0-9_]*'),
        ('WS',     r'\s+'),
        ('ERROR',  r'.'),
    ]

    def __init__(self, text):
        self.text = text
        self.tokens = self.tokenize()
        self.pos = 0

    def tokenize(self):
        tokens = []
        regex = '|'.join('(?P<%s>%s)' % pair for pair in self.TOKEN_SPEC)
        for mo in re.finditer(regex, self.text):
            kind = mo.lastgroup
            value = mo.group()
            if kind == 'WS':
                continue
            elif kind == 'ERROR':
                tokens.append(Token('INVALID', value, mo.start()))
            else:
                tokens.append(Token(kind, value, mo.start()))
        tokens.append(Token('EOF', '$', len(self.text)))
        return tokens

    def next_token(self):
        if self.pos < len(self.tokens):
            token = self.tokens[self.pos]
            self.pos += 1
            return token
        return self.tokens[-1]

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]

class Parser:
    """
    Gramatica:
    E  -> T E'
    E' -> + T E' | epsilon
    T  -> F T'
    T' -> * F T' | epsilon
    F  -> ( E ) | id
    """
    def __init__(self, lexer):
        self.lexer = lexer
        self.current_token = self.lexer.next_token()
        self.errors = []
        self.is_valid = True

    def error(self, expected):
        self.is_valid = False
        msg = f"Erro na posicao {self.current_token.position}: esperado {expected}, encontrado '{self.current_token.value}'"
        self.errors.append(msg)
        # Recuperacao de erro simples: avanca ate encontrar algo que possa continuar
        while self.current_token.type not in ['PLUS', 'STAR', 'RPAREN', 'EOF']:
            self.current_token = self.lexer.next_token()

    def eat(self, token_type):
        if self.current_token.type == token_type:
            val = self.current_token.value
            self.current_token = self.lexer.next_token()
            return val
        else:
            self.error(token_type)
            return None

    def parse_E(self):
        # E -> T E'
        t_node = self.parse_T()
        e_prime_node = self.parse_E_prime()
        return ("E", t_node, e_prime_node)

    def parse_E_prime(self):
        # E' -> + T E' | epsilon
        if self.current_token.type == 'PLUS':
            op = self.eat('PLUS')
            t_node = self.parse_T()
            e_prime_node = self.parse_E_prime()
            return ("E'", op, t_node, e_prime_node)
        return ("E'", "epsilon")

    def parse_T(self):
        # T -> F T'
        f_node = self.parse_F()
        t_prime_node = self.parse_T_prime()
        return ("T", f_node, t_prime_node)

    def parse_T_prime(self):
        # T' -> * F T' | epsilon
        if self.current_token.type == 'STAR':
            op = self.eat('STAR')
            f_node = self.parse_F()
            t_prime_node = self.parse_T_prime()
            return ("T'", op, f_node, t_prime_node)
        return ("T'", "epsilon")

    def parse_F(self):
        # F -> ( E ) | id
        if self.current_token.type == 'LPAREN':
            self.eat('LPAREN')
            e_node = self.parse_E()
            self.eat('RPAREN')
            return ("F", "(", e_node, ")")
        elif self.current_token.type == 'ID':
            val = self.eat('ID')
            return ("F", val)
        else:
            self.error("ID ou '('")
            return ("F", "ERRO")

    def print_tree(self, node, indent=0):
        if isinstance(node, str):
            print("  " * indent + node)
        else:
            print("  " * indent + node[0])
            for child in node[1:]:
                self.print_tree(child, indent + 1)

def run_parser(expression):
    print(f"\nAnalisando: {expression}")
    lexer = Lexer(expression)
    parser = Parser(lexer)
    try:
        tree = parser.parse_E()
        if parser.current_token.type != 'EOF':
            parser.error("EOF")
        
        if parser.is_valid:
            print("Resultado: Expressao SINTATICAMENTE VALIDA")
        else:
            print("Resultado: Expressao INVALIDA")
            for err in parser.errors:
                print(f"  [!] {err}")
        
        print("\nArvore Sintatica:")
        parser.print_tree(tree)
    except Exception as e:
        print(f"Erro fatal durante o parsing: {e}")

if __name__ == "__main__":
    # Casos de teste
    run_parser("x + y * z")
    run_parser("(a + b) * c")
    run_parser("x + * y") # Erro proposital
    run_parser("((var1 + var2)") # Erro de parenteses
