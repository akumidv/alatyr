import alatyr


def test_package_imports() -> None:
    assert alatyr.__version__ == "0.0.0"


def test_core_imports_nothing_third_party() -> None:
    # The stdlib-only contract (design §13). The three names are the shape the design already
    # rejected a dependency for: declarations are YAML read by alatyr's own loader (D-ALATYR-YAML),
    # the graph is the core's own, the schema types its fields — importing any of these is a
    # contract break, not a style choice.
    import sys

    banned = {"yaml", "networkx", "pydantic"}
    assert banned.isdisjoint(sys.modules)
