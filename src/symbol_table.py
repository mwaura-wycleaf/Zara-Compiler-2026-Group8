# Owner: Member 1
# Week 1: Symbol table (add, update, search, retrieve)
class SymbolTable:
    def __init__(self):
        self.symbols = {}
        
    def add(self, name, data_type, value=None):
        valid_types = {"Integer", "Float", "String", "Array", "Stack"}
        
        if data_type not in valid_types:
            raise ValueError(f"Invalid data type: {data_type}")
        
        if name in self.symbols:
            raise ValueError(f"Symbol '{name}' already exists")

        self.symbols[name] = {
            "type": data_type,
            "value": value
        }
        
    def search(self, name):
        return name in self.symbols
    
    def retrieve(self, name):
        if name not in self.symbols:
            raise KeyError(f"Symbol '{name}' does not exist")

        return self.symbols[name]

    def update(self, name, value):
        if name not in self.symbols:
            raise KeyError(f"Symbol '{name}' does not exist")

        self.symbols[name]["value"] = value
 