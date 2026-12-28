
# Owner: Member 3
# Week 4: SLR(1) Bottom-Up Parser

from dataclasses import dataclass, field

from src.lexer import tokenize


EPSILON = "EPSILON"


@dataclass
class ParseNode:
    """A node in the Zara concrete parse tree."""
    symbol: str
    children: list = field(default_factory=list)
    value: object = None

    def __repr__(self):
        if self.value is not None:
            return f"{self.symbol}({self.value!r})"

        return (
            f"{self.symbol}("
            + ", ".join(repr(child) for child in self.children)
            + ")"
        )


class SLRParserError(Exception):
    """Raised when Zara source code contains invalid syntax."""
    pass


class SLRParser:

    def __init__(self):

        self.productions = [
            # Augmented grammar
            ("S'", ("Program",)),

            # Program
            ("Program", ("DeclarationList",)),

            # Declaration list: supports empty programs
            ("DeclarationList", ()),
            ("DeclarationList", (
                "DeclarationList", "Declaration"
            )),

            # Declarations
            ("Declaration", ("VariableDeclaration",)),
            ("Declaration", ("FunctionDeclaration",)),
            ("Declaration", ("Statement",)),

            # Variable declarations
            ("VariableDeclaration", (
                "Type", "IDENTIFIER", "SEMICOLON"
            )),
            ("VariableDeclaration", (
                "Type", "IDENTIFIER", "ASSIGN",
                "Expression", "SEMICOLON"
            )),

            # Types
            ("Type", ("INTEGER",)),
            ("Type", ("FLOAT",)),
            ("Type", ("STRING",)),
            ("Type", ("BOOLEAN",)),
            ("Type", ("ARRAY",)),
            ("Type", ("STACK",)),

            # Function declarations
            ("FunctionDeclaration", (
                "FUNCTION", "IDENTIFIER",
                "LEFT_PAREN", "ParametersOpt",
                "RIGHT_PAREN", "Block"
            )),

            ("ParametersOpt", ("Parameters",)),
            ("ParametersOpt", ()),

            ("Parameters", ("Parameter",)),
            ("Parameters", (
                "Parameters", "COMMA", "Parameter"
            )),

            ("Parameter", ("Type", "IDENTIFIER")),

            # Blocks
            ("Block", (
                "LEFT_BRACE", "BlockItemsOpt", "RIGHT_BRACE"
            )),

            ("BlockItemsOpt", ("BlockItems",)),
            ("BlockItemsOpt", ()),

            ("BlockItems", ("Declaration",)),
            ("BlockItems", (
                "BlockItems", "Declaration"
            )),

            # Statements
            ("Statement", ("Assignment",)),
            ("Statement", ("IfStatement",)),
            ("Statement", ("ForStatement",)),
            ("Statement", ("DoWhileStatement",)),
            ("Statement", ("ReturnStatement",)),
            ("Statement", ("Block",)),
            ("Statement", ("ExpressionStatement",)),

            # Assignments
            ("Assignment", (
                "IDENTIFIER", "ASSIGN",
                "Expression", "SEMICOLON"
            )),

            # If / else
            ("IfStatement", (
                "IF", "LEFT_PAREN", "Expression",
                "RIGHT_PAREN", "Block", "ElseOpt"
            )),

            ("ElseOpt", ("ELSE", "Block")),
            ("ElseOpt", ()),

            # For loops
            ("ForStatement", (
                "FOR", "LEFT_PAREN",
                "ForInitializerOpt", "SEMICOLON",
                "ExpressionOpt", "SEMICOLON",
                "ForUpdateOpt", "RIGHT_PAREN",
                "Block"
            )),

            ("ForInitializerOpt", ("ForInitializer",)),
            ("ForInitializerOpt", ()),

            ("ForInitializer", (
                "Type", "IDENTIFIER"
            )),

            ("ForInitializer", (
                "Type", "IDENTIFIER", "ASSIGN", "Expression"
            )),

            ("ForInitializer", (
                "IDENTIFIER", "ASSIGN", "Expression"
            )),

            ("ExpressionOpt", ("Expression",)),
            ("ExpressionOpt", ()),

            ("ForUpdateOpt", ("ForUpdate",)),
            ("ForUpdateOpt", ()),

            ("ForUpdate", (
                "IDENTIFIER", "ASSIGN", "Expression"
            )),

            # Do-while loops
            ("DoWhileStatement", (
                "DO", "Block", "WHILE",
                "LEFT_PAREN", "Expression",
                "RIGHT_PAREN", "SEMICOLON"
            )),

            # Return statements
            ("ReturnStatement", (
                "RETURN", "ExpressionOpt", "SEMICOLON"
            )),

            # Expression statements
            ("ExpressionStatement", (
                "Expression", "SEMICOLON"
            )),

            # Expression precedence
            ("Expression", ("LogicalOr",)),

            ("LogicalOr", (
                "LogicalOr", "OR", "LogicalAnd"
            )),
            ("LogicalOr", ("LogicalAnd",)),

            ("LogicalAnd", (
                "LogicalAnd", "AND", "Equality"
            )),
            ("LogicalAnd", ("Equality",)),

            ("Equality", (
                "Equality", "EQUAL", "Comparison"
            )),
            ("Equality", (
                "Equality", "NOT_EQUAL", "Comparison"
            )),
            ("Equality", ("Comparison",)),

            ("Comparison", (
                "Comparison", "LESS", "Term"
            )),
            ("Comparison", (
                "Comparison", "GREATER", "Term"
            )),
            ("Comparison", (
                "Comparison", "LESS_EQUAL", "Term"
            )),
            ("Comparison", (
                "Comparison", "GREATER_EQUAL", "Term"
            )),
            ("Comparison", ("Term",)),

            ("Term", ("Term", "PLUS", "Factor")),
            ("Term", ("Term", "MINUS", "Factor")),
            ("Term", ("Factor",)),

            ("Factor", ("Factor", "MULTIPLY", "Unary")),
            ("Factor", ("Factor", "DIVIDE", "Unary")),
            ("Factor", ("Factor", "MODULO", "Unary")),
            ("Factor", ("Unary",)),

            # Unary expressions
            ("Unary", ("NOT", "Unary")),
            ("Unary", ("MINUS", "Unary")),
            ("Unary", ("Primary",)),

            # Primary expressions
            ("Primary", (
                "LEFT_PAREN", "Expression", "RIGHT_PAREN"
            )),
            ("Primary", ("IDENTIFIER",)),
            ("Primary", ("FunctionCall",)),
            ("Primary", ("ArrayLiteral",)),
            ("Primary", ("INTEGER_LITERAL",)),
            ("Primary", ("FLOAT_LITERAL",)),
            ("Primary", ("STRING_LITERAL",)),
            ("Primary", ("TRUE",)),
            ("Primary", ("FALSE",)),

            # Function calls
            ("FunctionCall", (
                "IDENTIFIER", "LEFT_PAREN",
                "ArgumentsOpt", "RIGHT_PAREN"
            )),

            ("ArgumentsOpt", ("Arguments",)),
            ("ArgumentsOpt", ()),

            ("Arguments", ("Expression",)),
            ("Arguments", (
                "Arguments", "COMMA", "Expression"
            )),

            # Array literals
            ("ArrayLiteral", (
                "LEFT_BRACKET", "ArrayElementsOpt",
                "RIGHT_BRACKET"
            )),

            ("ArrayElementsOpt", ("ArrayElements",)),
            ("ArrayElementsOpt", ()),

            ("ArrayElements", ("Expression",)),
            ("ArrayElements", (
                "ArrayElements", "COMMA", "Expression"
            )),
        ]

        # Identify grammar symbols
        self.nonterminals = {
            lhs for lhs, _ in self.productions
        }

        self.terminals = {
            symbol
            for _, rhs in self.productions
            for symbol in rhs
            if symbol not in self.nonterminals
        }

        self.terminals.add("EOF")

        self.first = {}
        self.follow = {}

        self.states = []
        self.transitions = {}

        self.action_table = {}
        self.goto_table = {}

        self.calculate_first()
        self.calculate_follow()
        self.build_states()
        self.build_parsing_tables()

    # -----------------------------------------------------
    # FIRST SETS
    # -----------------------------------------------------

    def first_of_sequence(self, symbols):

        if not symbols:
            return {EPSILON}

        result = set()

        for symbol in symbols:

            if symbol in self.terminals:
                result.add(symbol)
                return result

            symbol_first = self.first.get(symbol, set())

            result.update(symbol_first - {EPSILON})

            if EPSILON not in symbol_first:
                return result

        result.add(EPSILON)

        return result

    def calculate_first(self):

        self.first = {
            symbol: set()
            for symbol in self.nonterminals | self.terminals
        }

        for terminal in self.terminals:
            self.first[terminal].add(terminal)

        changed = True

        while changed:

            changed = False

            for lhs, rhs in self.productions:

                before = len(self.first[lhs])

                if not rhs:
                    self.first[lhs].add(EPSILON)

                else:
                    self.first[lhs].update(
                        self.first_of_sequence(rhs)
                    )

                if len(self.first[lhs]) != before:
                    changed = True

    # -----------------------------------------------------
    # FOLLOW SETS
    # -----------------------------------------------------

    def calculate_follow(self):

        self.follow = {
            symbol: set()
            for symbol in self.nonterminals
        }

        self.follow["Program"].add("EOF")

        changed = True

        while changed:

            changed = False

            for lhs, rhs in self.productions:

                for index, symbol in enumerate(rhs):

                    if symbol not in self.nonterminals:
                        continue

                    suffix = rhs[index + 1:]

                    suffix_first = self.first_of_sequence(suffix)

                    before = len(self.follow[symbol])

                    self.follow[symbol].update(
                        suffix_first - {EPSILON}
                    )

                    if EPSILON in suffix_first:
                        self.follow[symbol].update(
                            self.follow[lhs]
                        )

                    if len(self.follow[symbol]) != before:
                        changed = True

    # -----------------------------------------------------
    # LR(0) CLOSURE
    # -----------------------------------------------------

    def closure(self, items):

        result = set(items)

        changed = True

        while changed:

            changed = False

            for production_index, dot_position in list(result):

                lhs, rhs = self.productions[production_index]

                if dot_position >= len(rhs):
                    continue

                next_symbol = rhs[dot_position]

                if next_symbol not in self.nonterminals:
                    continue

                for index, (new_lhs, _) in enumerate(
                    self.productions
                ):

                    if new_lhs == next_symbol:

                        item = (index, 0)

                        if item not in result:
                            result.add(item)
                            changed = True

        return frozenset(result)

    # -----------------------------------------------------
    # LR(0) GOTO
    # -----------------------------------------------------

    def goto(self, items, symbol):

        moved_items = set()

        for production_index, dot_position in items:

            lhs, rhs = self.productions[production_index]

            if (
                dot_position < len(rhs)
                and rhs[dot_position] == symbol
            ):

                moved_items.add(
                    (production_index, dot_position + 1)
                )

        if not moved_items:
            return frozenset()

        return self.closure(moved_items)

    # -----------------------------------------------------
    # BUILD LR(0) STATES
    # -----------------------------------------------------

    def build_states(self):

        start_state = self.closure({(0, 0)})

        self.states = [start_state]
        self.transitions = {}

        state_numbers = {
            start_state: 0
        }

        queue = [start_state]

        symbols = sorted(
            self.terminals | self.nonterminals
        )

        while queue:

            current_state = queue.pop(0)

            current_number = state_numbers[current_state]

            for symbol in symbols:

                next_state = self.goto(
                    current_state,
                    symbol
                )

                if not next_state:
                    continue

                if next_state not in state_numbers:

                    new_number = len(self.states)

                    state_numbers[next_state] = new_number

                    self.states.append(next_state)

                    queue.append(next_state)

                target_number = state_numbers[next_state]

                self.transitions[
                    (current_number, symbol)
                ] = target_number

    # -----------------------------------------------------
    # BUILD ACTION AND GOTO TABLES
    # -----------------------------------------------------

    def add_action(self, state, terminal, action):

        key = (state, terminal)

        if key in self.action_table:

            existing = self.action_table[key]

            if existing != action:

                raise SLRParserError(
                    f"SLR conflict in state {state} "
                    f"on {terminal}: "
                    f"{existing} versus {action}"
                )

        self.action_table[key] = action

    def build_parsing_tables(self):

        self.action_table = {}
        self.goto_table = {}

        for state_number, state in enumerate(self.states):

            for production_index, dot_position in state:

                lhs, rhs = self.productions[production_index]

                # Shift or GOTO
                if dot_position < len(rhs):

                    next_symbol = rhs[dot_position]

                    target = self.transitions.get(
                        (state_number, next_symbol)
                    )

                    if target is None:
                        continue

                    if next_symbol in self.terminals:

                        self.add_action(
                            state_number,
                            next_symbol,
                            ("shift", target)
                        )

                    else:

                        self.goto_table[
                            (state_number, next_symbol)
                        ] = target

                # Completed production
                else:

                    if production_index == 0:

                        self.add_action(
                            state_number,
                            "EOF",
                            ("accept",)
                        )

                    else:

                        for terminal in self.follow[lhs]:

                            self.add_action(
                                state_number,
                                terminal,
                                ("reduce", production_index)
                            )

    # -----------------------------------------------------
    # SHIFT-REDUCE PARSING
    # -----------------------------------------------------

    def parse(self, source_code):

        tokens = tokenize(source_code)

        if not tokens:
            raise SLRParserError(
                "Lexer returned no tokens."
            )

        if tokens[-1].type != "EOF":
            raise SLRParserError(
                "Token stream does not end with EOF."
            )

        state_stack = [0]
        node_stack = []

        position = 0

        while True:

            state = state_stack[-1]
            token = tokens[position]

            action = self.action_table.get(
                (state, token.type)
            )

            if action is None:

                raise SLRParserError(
                    f"Unexpected token {token.value!r} "
                    f"({token.type}) at line {token.line}, "
                    f"column {token.column}."
                )

            operation = action[0]

            # SHIFT
            if operation == "shift":

                next_state = action[1]

                node_stack.append(
                    ParseNode(
                        symbol=token.type,
                        value=token.value
                    )
                )

                state_stack.append(next_state)

                position += 1

            # REDUCE
            elif operation == "reduce":

                production_index = action[1]

                lhs, rhs = self.productions[production_index]

                number_to_pop = len(rhs)

                if number_to_pop:

                    if number_to_pop > len(node_stack):
                        raise SLRParserError(
                            "Invalid parser stack during reduction."
                        )

                    children = node_stack[-number_to_pop:]

                    del node_stack[-number_to_pop:]
                    del state_stack[-number_to_pop:]

                else:

                    children = []

                new_node = ParseNode(
                    symbol=lhs,
                    children=children
                )

                node_stack.append(new_node)

                current_state = state_stack[-1]

                next_state = self.goto_table.get(
                    (current_state, lhs)
                )

                if next_state is None:

                    raise SLRParserError(
                        f"Missing GOTO entry for "
                        f"state {current_state} and {lhs}."
                    )

                state_stack.append(next_state)

            # ACCEPT
            elif operation == "accept":

                if not node_stack:
                    raise SLRParserError(
                        "Parser accepted without producing a parse tree."
                    )

                return node_stack[-1]


# ---------------------------------------------------------
# PUBLIC PARSER INTERFACE
# ---------------------------------------------------------

_parser = SLRParser()


def parse(source_code):
    """
    Parse Zara source code using the SLR(1) parser.

    Returns:
        ParseNode: Root node of the concrete parse tree.

    Raises:
        SLRParserError: If the source code contains invalid syntax.
    """
    return _parser.parse(source_code)
