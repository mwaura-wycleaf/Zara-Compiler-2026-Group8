"""OOP tests (Member 2, Week 9). Run: pytest tests/"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from oop import build_class_table  # noqa: E402
from recursive_parser import parse  # noqa: E402

SAMPLES = os.path.join(os.path.dirname(__file__), "..", "samples")

HIERARCHY = """
class Animal {
    int legs;
    string name;
    int speak(int times) { return times * 2; }
    int describe() { return legs; }
}
class Dog extends Animal {
    int speak(int times) { return times * 3; }
    int bark() { return legs + 1; }
}
class Puppy extends Dog {
    int age;
    int play() { return age; }
}
"""


def table_for(source):
    program, parse_errors = parse(source)
    assert parse_errors == [], parse_errors
    return build_class_table(program)


def errors_for(source):
    return table_for(source).errors


# ------------------------------------------------------------- hierarchy

def test_valid_hierarchy_has_no_errors():
    assert table_for(HIERARCHY).errors == []


def test_ancestors_nearest_first():
    t = table_for(HIERARCHY)
    assert t.ancestors("Puppy") == ["Dog", "Animal"]
    assert t.ancestors("Animal") == []


def test_is_subclass():
    t = table_for(HIERARCHY)
    assert t.is_subclass("Puppy", "Animal")
    assert t.is_subclass("Dog", "Dog")
    assert not t.is_subclass("Animal", "Dog")


def test_class_assignable():
    t = table_for(HIERARCHY)
    assert t.class_assignable("Animal", "Dog")          # Animal a = new Dog();
    assert not t.class_assignable("Dog", "Animal")      # Dog d = new Animal(); is wrong
    assert not t.class_assignable("Dog", "int")


def test_hierarchy_text_mentions_override():
    text = table_for(HIERARCHY).hierarchy()
    assert "Dog (extends Animal)" in text
    assert "[overrides]" in text


# ------------------------------------------------------ fields and methods

def test_inherited_field_lookup():
    f = table_for(HIERARCHY).lookup_field("Puppy", "legs")
    assert f is not None and f.owner == "Animal" and f.type_name == "int"


def test_unknown_field_returns_none():
    assert table_for(HIERARCHY).lookup_field("Dog", "wings") is None


def test_inherited_method_lookup():
    t = table_for(HIERARCHY)
    assert t.resolve_call("Puppy", "describe") == "Animal.describe"
    assert t.resolve_call("Puppy", "bark") == "Dog.bark"


def test_override_resolves_to_subclass():
    t = table_for(HIERARCHY)
    assert t.resolve_call("Animal", "speak") == "Animal.speak"
    assert t.resolve_call("Dog", "speak") == "Dog.speak"
    assert t.resolve_call("Puppy", "speak") == "Dog.speak"


def test_unknown_method_returns_none():
    assert table_for(HIERARCHY).resolve_call("Dog", "fly") is None


# ------------------------------------------------------ object creation

def test_new_known_class_ok():
    t = table_for(HIERARCHY)
    assert t.check_new("Dog", 0, 1) is True
    assert t.errors == []


def test_new_unknown_class_error():
    t = table_for(HIERARCHY)
    assert t.check_new("Cat", 0, 7) is False
    assert "unknown class 'Cat'" in t.errors[-1]


def test_new_with_arguments_error():
    t = table_for(HIERARCHY)
    assert t.check_new("Dog", 2, 3) is False
    assert "no constructor" in t.errors[-1]


# --------------------------------------------- layout and method tables

def test_field_layout_parent_first():
    t = table_for(HIERARCHY)
    assert t.field_layout("Animal") == [("legs", 0, "Animal"), ("name", 1, "Animal")]
    assert [(n, o) for n, o, _ in t.field_layout("Puppy")] == [
        ("legs", 0), ("name", 1), ("age", 2)]
    assert t.object_size("Puppy") == 3


def test_vtable_override_keeps_slot():
    t = table_for(HIERARCHY)
    assert list(t.vtable("Animal")) == ["speak", "describe"]
    assert list(t.vtable("Dog")) == ["speak", "describe", "bark"]   # same order
    assert t.vtable("Dog")["speak"] == "Dog"
    assert t.vtable("Puppy")["describe"] == "Animal"


# ------------------------------------------------------------- errors

def test_unknown_parent():
    assert any("unknown class 'Missing'" in e
               for e in errors_for("class C extends Missing { }"))


def test_inheritance_cycle_reported_once_and_terminates():
    errs = errors_for("class A extends B { } class B extends A { }")
    assert len([e for e in errs if "cycle" in e]) == 1
    assert "A -> B -> A" in errs[0]


def test_class_extending_itself():
    assert any("cycle" in e for e in errors_for("class A extends A { }"))


def test_duplicate_class():
    assert any("already defined" in e for e in errors_for("class A { } class A { }"))


def test_duplicate_member():
    assert any("'x' is already defined" in e for e in errors_for("class D { int x; int x; }"))


def test_field_and_method_share_a_namespace():
    assert errors_for("class D { int x; int x() { return 1; } }")


def test_unknown_field_type():
    assert any("unknown type 'Ghost'" in e for e in errors_for("class E { Ghost g; }"))


def test_unknown_parameter_type():
    assert errors_for("class E { int f(Ghost g) { return 1; } }")


def test_field_redeclared_in_subclass():
    errs = errors_for("class A { int x; } class B extends A { int x; }")
    assert any("already defined in parent class 'A'" in e for e in errs)


def test_override_with_different_signature():
    errs = errors_for(
        "class A { int f(int a) { return a; } }"
        "class B extends A { int f(int a, int b) { return a; } }"
    )
    assert any("different signature" in e for e in errs)


def test_override_with_different_return_type():
    errs = errors_for(
        "class A { int f() { return 1; } }"
        "class B extends A { float f() { return 1.5; } }"
    )
    assert any("different signature" in e for e in errs)


def test_object_typed_field_is_valid():
    assert errors_for("class Engine { } class Car { Engine e; }") == []


# ------------------------------------------------------------ sample files

def test_week9_sample_is_clean():
    with open(os.path.join(SAMPLES, "week9.zara"), encoding="utf-8") as f:
        t = table_for(f.read())
    assert t.errors == []
    assert t.resolve_call("Puppy", "speak") == "Dog.speak"


def test_week9_error_sample():
    with open(os.path.join(SAMPLES, "week9_errors.zara"), encoding="utf-8") as f:
        t = table_for(f.read())
    assert len(t.errors) == 6
    lines = [int(e.split("line ")[1].split(":")[0]) for e in t.errors]
    assert lines == sorted(lines)               # reported in source order