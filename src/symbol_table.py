
# Owner: Member 1 / Member 3
# Week 1: Symbol table
# Week 5: Nested scope support for semantic analysis


class SymbolTable:
    """Stores Zara symbols and manages nested scopes."""

    VALID_TYPES = {
        "Integer",
        "Float",
        "String",
        "Boolean",
        "Array",
        "Stack"
    }

    def __init__(self):
        # Each dictionary represents one scope.
        self.scopes = [{}]
        # Preserve compatibility with Member 1's original implementation.
        self.symbols = self.scopes[0]

    def enter_scope(self):
        """Create and enter a new nested scope."""
        self.scopes.append({})

    def exit_scope(self):
        """Leave the current scope."""
        if len(self.scopes) == 1:
            raise RuntimeError("Cannot exit the global scope")

        self.scopes.pop()

    def add(self, name, data_type, value=None):
        """Add a symbol to the current scope."""
        if data_type not in self.VALID_TYPES:
            raise ValueError(f"Invalid data type: {data_type}")

        current_scope = self.scopes[-1]

        if name in current_scope:
            raise ValueError(f"Symbol '{name}' already exists")

        current_scope[name] = {
            "type": data_type,
            "value": value
        }

    def declare(self, name, data_type, value=None):
        """Declare a symbol in the current scope."""
        self.add(name, data_type, value)

    def search(self, name):
        """Check whether a symbol exists in any active scope."""
        return any(name in scope for scope in reversed(self.scopes))

    def lookup(self, name):
        """Find a symbol, starting from the innermost scope."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]

        return None

    def retrieve(self, name):
        """Retrieve a symbol or raise KeyError."""
        symbol = self.lookup(name)

        if symbol is None:
            raise KeyError(f"Symbol '{name}' does not exist")

        return symbol

    def update(self, name, value):
        """Update the nearest existing symbol."""
        for scope in reversed(self.scopes):
            if name in scope:
                scope[name]["value"] = value
                return

        raise KeyError(f"Symbol '{name}' does not exist")
