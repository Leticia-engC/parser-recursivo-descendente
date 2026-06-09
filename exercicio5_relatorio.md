# Relatório Técnico: Parser Recursivo Descendente para Expressões Aritméticas

## 1. Introdução
Este relatório descreve a implementação de um analisador sintático (parser) recursivo descendente para uma gramática de expressões aritméticas, desenvolvido em Python. O sistema é capaz de validar expressões que contêm identificadores reais, operadores de soma (`+`) e multiplicação (`*`), além de parênteses.

## 2. Decisões de Projeto

### 2.1. Gramática Utilizada
Para evitar a recursão à esquerda (que causaria um loop infinito em um parser recursivo descendente), a gramática foi transformada:
- $E \to T E'$
- $E' \to + T E' \mid \epsilon$
- $T \to F T'$
- $T' \to * F T' \mid \epsilon$
- $F \to ( E ) \mid id$

### 2.2. Arquitetura do Sistema
O programa foi dividido em duas partes principais:
1.  **Lexer (Analisador Léxico):** Utiliza expressões regulares para identificar os tokens (`ID`, `PLUS`, `STAR`, `LPAREN`, `RPAREN`). Ele lida com identificadores reais (como `var1`, `x`, `y`) e ignora espaços em branco.
2.  **Parser (Analisador Sintático):** Implementado como uma classe onde cada não-terminal da gramática possui um método correspondente. A árvore sintática é construída como uma estrutura de tuplas aninhadas durante a análise.

### 2.3. Recuperação de Erros (Bônus)
Foi implementada uma estratégia de recuperação de erros simples por **pânico**. Quando o parser encontra um token inesperado:
- Ele registra a posição e o erro.
- Ele descarta tokens até encontrar um símbolo de sincronização (como `+`, `*`, `)` ou o fim da string) para tentar continuar a análise e encontrar mais erros potenciais.

## 3. Casos de Teste

| Entrada | Resultado Esperado | Resultado Obtido |
| :--- | :--- | :--- |
| `x + y * z` | Válida | Válida |
| `(a + b) * c` | Válida | Válida |
| `x + * y` | Inválida (Erro após `+`) | Inválida (Reporta erro na pos 4) |
| `((var1 + var2)` | Inválida (Parêntese aberto) | Inválida (Reporta erro de EOF) |

## 4. Conclusão
O parser cumpre todos os requisitos do enunciado, fornecendo uma visualização clara da árvore sintática e demonstrando resiliência a erros comuns de sintaxe através do mecanismo de recuperação.

---
**Desenvolvido por:** Manus AI
**Data:** 08 de Junho de 2026
