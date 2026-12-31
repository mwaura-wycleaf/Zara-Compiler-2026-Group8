# Owner: Member 2
# Week 9: Classes, objects, inheritance

"""Object-oriented support for Zara (Week 9).

Builds a class table from the parsed program and answers the questions the
other phases ask about classes:

  * semantic analyzer: does this class/field/method exist? is a Dog an Animal?
  * code generator:    object layout (field offsets) and method tables.

Zara supports single inheritance with method overriding. Overloading is not
supported: a subclass method with the same name as an inherited one must have
the same signature. Zara has no constructors: `new Dog()` takes no arguments.
Methods use fields of their own class directly (no `this` keyword).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ast_nodes import ArrayDecl, ClassDecl, FunctionDecl, StackDecl, VarDecl

BUILTIN_TYPES = ("int", "float", "string")


@dataclass
class FieldInfo:
    name: str
    kind: str                      # "var", "array" or "stack"
    type_name: str                 # variable type, or element type for array/stack
    owner: str                     # class that declares it
    line: int
    size: Optional[int] = None     # arrays only

    @property
    def display(self) -> str:
        if self.kind == "array":
            return f"array {self.type_name}[{self.size}]"
        if self.kind == "stack":
            return f"stack {self.type_name}"
        return self.type_name


@dataclass
class MethodInfo:
    name: str
    return_type: str
    param_types: list[str]
    owner: str
    line: int
    node: FunctionDecl = field(repr=False, default=None)

    @property
    def signature(self) -> tuple:
        return (tuple(self.param_types), self.return_type)

    @property
    def display(self) -> str:
        return f"{self.name}({', '.join(self.param_types)}) -> {self.return_type}"


@dataclass
class ClassInfo:
    name: str
    parent: Optional[str]
    line: int
    fields: dict[str, FieldInfo] = field(default_factory=dict)
    methods: dict[str, MethodInfo] = field(default_factory=dict)


def _error_line(message: str) -> int:
    """Line number inside 'Semantic error at line N: ...' (for sorting)."""
    return int(message.split("line ")[1].split(":")[0])


class ClassTable:
    def __init__(self):
        self.classes: dict[str, ClassInfo] = {}
        self.errors: list[str] = []

    # ------------------------------------------------------------- building

    @classmethod
    def from_program(cls, program) -> "ClassTable":
        table = cls()
        decls = [i for i in program.items if isinstance(i, ClassDecl)]
        table._register(decls)
        table._check_parents()
        table._collect_members(decls)
        table._check_inheritance()
        table.errors.sort(key=_error_line)          # report in source order
        return table

    def _error(self, line: int, message: str) -> None:
        self.errors.append(f"Semantic error at line {line}: {message}")

    def _register(self, decls: list[ClassDecl]) -> None:
        for d in decls:
            if d.name in self.classes:
                self._error(d.line, f"class '{d.name}' is already defined "
                                    f"(line {self.classes[d.name].line})")
                continue
            self.classes[d.name] = ClassInfo(d.name, d.parent, d.line)

    def _check_parents(self) -> None:
        for info in self.classes.values():
            if info.parent is not None and info.parent not in self.classes:
                self._error(info.line, f"class '{info.name}' extends unknown "
                                       f"class '{info.parent}'")
                info.parent = None
        # Inheritance cycles: report once, then cut the cycle so that later
        # walks up the hierarchy always terminate.
        for info in self.classes.values():
            seen = [info.name]
            cur = info.parent
            while cur is not None:
                if cur in seen:
                    path = seen[seen.index(cur):] + [cur]
                    self._error(info.line, "inheritance cycle: " + " -> ".join(path))
                    info.parent = None
                    break
                seen.append(cur)
                cur = self.classes[cur].parent

    def _check_type(self, type_name: str, line: int, allow_void: bool = False) -> None:
        if type_name in BUILTIN_TYPES or type_name in self.classes:
            return
        if allow_void and type_name == "void":
            return
        self._error(line, f"unknown type '{type_name}'")

    def _collect_members(self, decls: list[ClassDecl]) -> None:
        done = set()
        for d in decls:
            if d.name in done:
                continue                       # duplicate class, already reported
            done.add(d.name)
            info = self.classes[d.name]
            for m in d.members:
                if isinstance(m, FunctionDecl):
                    self._add_method(info, m)
                elif isinstance(m, (VarDecl, ArrayDecl, StackDecl)):
                    self._add_field(info, m)

    def _name_taken(self, info: ClassInfo, name: str, line: int) -> bool:
        if name in info.fields or name in info.methods:
            self._error(line, f"'{name}' is already defined in class '{info.name}'")
            return True
        return False

    def _add_field(self, info: ClassInfo, m) -> None:
        if self._name_taken(info, m.name, m.line):
            return
        if isinstance(m, ArrayDecl):
            f = FieldInfo(m.name, "array", m.element_type, info.name, m.line, m.size)
            self._check_type(m.element_type, m.line)
        elif isinstance(m, StackDecl):
            f = FieldInfo(m.name, "stack", m.element_type, info.name, m.line)
            self._check_type(m.element_type, m.line)
        else:
            f = FieldInfo(m.name, "var", m.type_name, info.name, m.line)
            self._check_type(m.type_name, m.line)
        info.fields[m.name] = f

    def _add_method(self, info: ClassInfo, m: FunctionDecl) -> None:
        if self._name_taken(info, m.name, m.line):
            return
        self._check_type(m.return_type, m.line, allow_void=True)
        for p in m.params:
            self._check_type(p.type_name, p.line)
        info.methods[m.name] = MethodInfo(
            m.name, m.return_type, [p.type_name for p in m.params],
            info.name, m.line, m,
        )

    def _check_inheritance(self) -> None:
        for info in self.classes.values():
            for f in info.fields.values():
                inherited = self._find_in_ancestors(info.name, "fields", f.name)
                if inherited:
                    self._error(f.line, f"field '{f.name}' in class '{info.name}' "
                                        f"is already defined in parent class "
                                        f"'{inherited.owner}'")
            for m in info.methods.values():
                inherited = self._find_in_ancestors(info.name, "methods", m.name)
                if inherited and inherited.signature != m.signature:
                    self._error(m.line,
                                f"method '{m.name}' in class '{info.name}' "
                                f"overrides {inherited.owner}.{inherited.display} "
                                f"with a different signature ({m.display}); "
                                f"overloading is not supported")

    def _find_in_ancestors(self, class_name: str, kind: str, name: str):
        for anc in self.ancestors(class_name):
            found = getattr(self.classes[anc], kind).get(name)
            if found:
                return found
        return None

    # -------------------------------------------------------------- queries

    def is_class(self, name: str) -> bool:
        return name in self.classes

    def is_type(self, name: str) -> bool:
        return name in BUILTIN_TYPES or name in self.classes

    def ancestors(self, class_name: str) -> list[str]:
        """Parent, grandparent, ... (nearest first)."""
        result: list[str] = []
        info = self.classes.get(class_name)
        cur = info.parent if info else None
        while cur is not None and cur in self.classes and cur not in result \
                and cur != class_name:
            result.append(cur)
            cur = self.classes[cur].parent
        return result

    def is_subclass(self, child: str, parent: str) -> bool:
        """True if child is parent or inherits from it."""
        return child == parent or parent in self.ancestors(child)

    def class_assignable(self, target: str, source: str) -> bool:
        """May a value of class `source` be stored in a variable of class `target`?"""
        return self.is_class(target) and self.is_class(source) \
            and self.is_subclass(source, target)

    def lookup_field(self, class_name: str, field_name: str) -> Optional[FieldInfo]:
        for cname in [class_name] + self.ancestors(class_name):
            info = self.classes.get(cname)
            if info and field_name in info.fields:
                return info.fields[field_name]
        return None

    def lookup_method(self, class_name: str, method_name: str) -> Optional[MethodInfo]:
        """Nearest definition, searching the class then its ancestors."""
        for cname in [class_name] + self.ancestors(class_name):
            info = self.classes.get(cname)
            if info and method_name in info.methods:
                return info.methods[method_name]
        return None

    def resolve_call(self, class_name: str, method_name: str) -> Optional[str]:
        """Which method runs for obj.method(): e.g. 'Dog.speak'."""
        m = self.lookup_method(class_name, method_name)
        return f"{m.owner}.{m.name}" if m else None

    def check_new(self, class_name: str, arg_count: int, line: int) -> bool:
        """Validate `new ClassName(args)`. Records an error and returns False if bad."""
        if class_name not in self.classes:
            self._error(line, f"cannot create object of unknown class '{class_name}'")
            return False
        if arg_count != 0:
            self._error(line, f"class '{class_name}' has no constructor; "
                              f"'new {class_name}()' takes no arguments")
            return False
        return True

    # ---------------------------------------------------- code generation aid

    def field_layout(self, class_name: str) -> list[tuple[str, int, str]]:
        """[(field, offset, declaring class)], parent fields first.

        Every field occupies one slot (arrays and stacks are references).
        A subclass object starts with its parent's fields, so code written
        for a parent works on a child object.
        """
        layout = []
        for cname in reversed([class_name] + self.ancestors(class_name)):
            for f in self.classes[cname].fields.values():
                layout.append((f.name, len(layout), cname))
        return layout

    def object_size(self, class_name: str) -> int:
        return len(self.field_layout(class_name))

    def vtable(self, class_name: str) -> dict[str, str]:
        """{method name: class whose version runs}. An override keeps the slot."""
        table: dict[str, str] = {}
        for cname in reversed([class_name] + self.ancestors(class_name)):
            for name, m in self.classes[cname].methods.items():
                table[name] = m.owner
        return table

    # --------------------------------------------------------------- display

    def hierarchy(self) -> str:
        children: dict[Optional[str], list[str]] = {}
        for info in self.classes.values():
            children.setdefault(info.parent, []).append(info.name)

        lines: list[str] = []

        def show(name: str, depth: int) -> None:
            info = self.classes[name]
            pad = "    " * depth
            head = name if info.parent is None else f"{name} (extends {info.parent})"
            lines.append(pad + head)
            if info.fields:
                lines.append(pad + "    fields:  " + "; ".join(
                    f"{f.name}: {f.display}" for f in info.fields.values()))
            if info.methods:
                parts = []
                for m in info.methods.values():
                    over = self._find_in_ancestors(name, "methods", m.name)
                    parts.append(m.display + (" [overrides]" if over else ""))
                lines.append(pad + "    methods: " + "; ".join(parts))
            for child in children.get(name, []):
                show(child, depth + 1)

        for root in children.get(None, []):
            show(root, 0)
        return "\n".join(lines)


def build_class_table(program) -> ClassTable:
    return ClassTable.from_program(program)


if __name__ == "__main__":
    import sys
    from recursive_parser import parse

    if len(sys.argv) < 2:
        print("usage: python src/oop.py file.zara")
        raise SystemExit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        program, parse_errors = parse(f.read())
    table = build_class_table(program)

    print("CLASS HIERARCHY")
    print(table.hierarchy())
    print("\nOBJECT LAYOUT (field offsets, parent fields first)")
    for name in table.classes:
        layout = ", ".join(f"{f}@{o}" for f, o, _ in table.field_layout(name))
        print(f"  {name}: size {table.object_size(name)}  [{layout}]")
    print("\nMETHOD TABLES (which class's method runs)")
    for name in table.classes:
        entries = ", ".join(f"{m}->{o}.{m}" for m, o in table.vtable(name).items())
        print(f"  {name}: {entries}")
    errors = parse_errors + table.errors
    print()
    if errors:
        print("ERRORS:")
        for e in errors:
            print(" ", e)
    else:
        print("No errors.")