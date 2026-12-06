
from src.symbol_table import SymbolTable


def demonstrate_symbol_table():
    table = SymbolTable()

    # Register variables from samples/week1.zara
    table.add("age", "Integer", 21)
    table.add("price", "Float", 99.5)
    table.add("name", "String", "Wycliff")
    table.add("marks", "Array", [70, 80, 90])
    table.add("history", "Stack", [])

    # Register the function parameter and local variable
    table.add("studentName", "String", None)
    table.add("message", "String", "Student details")

    print("SYMBOL TABLE DEMONSTRATION")
    print("--------------------------")

    for name in table.symbols:
        print(f"{name}: {table.retrieve(name)}")

    print("\nSearch test:")
    print("age exists:", table.search("age"))
    print("salary exists:", table.search("salary"))

    print("\nUpdate test:")
    table.update("age", 22)
    print("Updated age:", table.retrieve("age"))


if __name__ == "__main__":
    demonstrate_symbol_table()
