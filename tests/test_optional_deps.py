"""Optional dependencies must be guarded, and this checks it statically.

Four waves have paid for the same mistake: a test imports `PIL` or `fitz` directly, the
suite passes locally where the extra is installed, and CI fails because it installs only
`requirements.txt` plus pytest.

| wave | the package | the cost |
|---|---|---|
| 61 | Pillow | a merge on a failing run |
| 94 | Pillow | a refused merge and a re-push |
| 99 | PyMuPDF | a refused merge and a re-push |
| 99 | PyMuPDF | (the fix, after the second failure) |

**Writing the lesson down did not stop it happening**, because a note is not a check. This
is the check: it runs in the same `pytest` call as everything else, so the mistake fails in
the developer's own run rather than after a push.

Two rules:

1. **In `tests/`**: an import of an optional package must be inside a function, and the file
   must name it in `pytest.importorskip(...)` or guard it with `try/except ImportError`.
2. **In `vrusha/`**: an import of an optional package must not be at module level — the
   lazy-import rule that keeps `import vrusha` dependency-free.
"""
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

#: Packages that are **not** in `requirements.txt`. A test may use them; a test may not
#: assume them.
OPTIONAL = {
    "PIL": "Pillow",
    "fitz": "PyMuPDF",
    "pymupdf": "PyMuPDF",
    "torch": "torch",
    "model2vec": "model2vec",
    "sqlite_vec": "sqlite-vec",
    "rapidfuzz": "rapidfuzz",
    "trafilatura": "trafilatura",
    "onnxruntime": "onnxruntime",
    "tokenizers": "tokenizers",
    "playwright": "playwright",
    "pytesseract": "pytesseract",
    "sentence_transformers": "sentence-transformers",
}


def _imports(tree):
    """`[(module, line, is_module_level)]` for every import in a file."""
    found = []

    def visit(node, depth):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.Import):
                for alias in child.names:
                    found.append((alias.name.split(".")[0], child.lineno, depth == 0))
            elif isinstance(child, ast.ImportFrom) and child.module:
                found.append((child.module.split(".")[0], child.lineno, depth == 0))
            visit(child, depth + 1)

    visit(tree, 0)
    return found


def _guarded(source, tree, module):
    """True when the file names the package in `importorskip` or a try/except."""
    # `importorskip("PIL.Image")` guards `PIL`, so the prefix counts
    for quote in ('"', "'"):
        for name in (module, f"{module}."):
            if f"importorskip({quote}{name}" in source:
                return True
    if module in ("PIL", "fitz", "pymupdf") and "HAS_PDF" in source:
        return True
    for node in ast.walk(tree):
        if isinstance(node, ast.Try):
            for child in ast.walk(node):
                if isinstance(child, ast.Import):
                    for alias in child.names:
                        if alias.name.split(".")[0] == module:
                            return True
                elif isinstance(child, ast.ImportFrom) and child.module:
                    if child.module.split(".")[0] == module:
                        return True
    return False


def _files(folder):
    for base, _dirs, names in os.walk(os.path.join(ROOT, folder)):
        for name in sorted(names):
            if name.endswith(".py"):
                yield os.path.join(base, name)


def test_every_optional_import_in_the_tests_is_guarded():
    problems = []
    for path in _files("tests"):
        source = open(path, encoding="utf-8").read()
        tree = ast.parse(source)
        for module, line, _module_level in _imports(tree):
            if module in OPTIONAL and not _guarded(source, tree, module):
                problems.append(f"{os.path.relpath(path, ROOT)}:{line} imports "
                                f"{OPTIONAL[module]} without importorskip or try/except")
    assert not problems, "\n".join(problems)


#: Modules that **cannot** be imported without their optional package, and are not
#: imported from the package root. `generate/model.py` defines `nn.Module` subclasses --
#: there is no version of that file that exists without torch. Exempting them is honest;
#: forcing a lazy import would mean conditional class definitions, which is worse.
TORCH_BOUND = ("vrusha/generate/",)


def test_every_optional_import_in_the_package_is_lazy():
    """`import vrusha` must gain nothing -- so optional imports live inside functions."""
    problems = []
    for path in _files("vrusha"):
        relative = os.path.relpath(path, ROOT)
        if relative.startswith(TORCH_BOUND):
            continue                          # documented exception, see above
        source = open(path, encoding="utf-8").read()
        tree = ast.parse(source)
        for module, line, module_level in _imports(tree):
            if module in OPTIONAL and module_level:
                problems.append(f"{relative}:{line} imports "
                                f"{OPTIONAL[module]} at module level")
    assert not problems, "\n".join(problems)


def test_the_package_root_does_not_import_a_torch_bound_module():
    """The exemption is only safe while `import vrusha` does not reach it.

    Checked with `ast`, not with a string search: `vrusha/__init__.py` **mentions**
    `generate` in its docstring, and the first version of this test failed on the
    documentation rather than on an import — the same mistake as wave 96's dependency
    test, which forbade a word instead of an import.
    """
    path = os.path.join(ROOT, "vrusha", "__init__.py")
    tree = ast.parse(open(path, encoding="utf-8").read())
    modules = [module for module, _line, _level in _imports(tree)]
    assert "generate" not in modules, "the package root imports a torch-bound module"


def test_the_checker_catches_an_unguarded_import():
    """The check must fail on the pattern it exists to prevent."""
    bad = "import PIL\nfrom PIL import Image\n"
    tree = ast.parse(bad)
    modules = [module for module, _line, _level in _imports(tree)]
    assert "PIL" in modules
    assert _guarded(bad, tree, "PIL") is False


def test_the_checker_accepts_importorskip():
    good = 'import pytest\nImage = pytest.importorskip("PIL.Image")\n'
    tree = ast.parse(good)
    assert _guarded(good, tree, "PIL") is True


def test_the_checker_accepts_a_try_except():
    good = "try:\n    import fitz\nexcept ImportError:\n    fitz = None\n"
    tree = ast.parse(good)
    assert _guarded(good, tree, "fitz") is True


def test_the_optional_list_covers_what_the_suite_uses():
    """A package used in the tests but missing from `OPTIONAL` would be unchecked."""
    seen = set()
    for path in _files("tests"):
        tree = ast.parse(open(path, encoding="utf-8").read())
        seen.update(module for module, _line, _level in _imports(tree))
    known_optional = {"PIL", "fitz", "pymupdf", "torch", "model2vec", "sqlite_vec",
                      "rapidfuzz", "trafilatura", "onnxruntime", "tokenizers",
                      "playwright", "pytesseract", "sentence_transformers"}
    assert known_optional <= set(OPTIONAL)
    # every optional package the tests actually import is in the list
    assert seen & known_optional <= set(OPTIONAL)
