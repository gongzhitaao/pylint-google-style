# pylint-google-style

Pylint plugins for the parts of the
[Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
that stock pylint and ruff do not check: import style, docstring sections,
naming, type annotations, comments and more.  Each module
holds one family of rules; every message cites its guide section below.

Google publishes an official
[`pylintrc`](https://google.github.io/styleguide/pylintrc) alongside the style
guide; these plugins fill the gaps it leaves.  Use them *together with*
Google's `pylintrc`, not instead of it.

## Installation

```bash
uv add --dev pylint-google-style
# or
pip install pylint-google-style
```

## Usage

Start from Google's official `pylintrc` as your baseline:

```bash
curl -O https://google.github.io/styleguide/pylintrc
```

Then enable the checkers you want by adding their modules to that
`.pylintrc`:

```ini
[MAIN]
load-plugins =
    pylint_google_style.accessor,
    pylint_google_style.class_docstring,
    pylint_google_style.comment,
    pylint_google_style.comprehension,
    pylint_google_style.conditional_expression,
    pylint_google_style.decorator,
    pylint_google_style.default_iterator,
    pylint_google_style.docstring,
    pylint_google_style.exception_name,
    pylint_google_style.implicit_false,
    pylint_google_style.import_format,
    pylint_google_style.import_module,
    pylint_google_style.lambda_function,
    pylint_google_style.main_guard,
    pylint_google_style.naming,
    pylint_google_style.nested_function,
    pylint_google_style.relative_import,
    pylint_google_style.resource,
    pylint_google_style.shebang,
    pylint_google_style.string_format,
    pylint_google_style.type_alias,
    pylint_google_style.type_annotation
```

Or on the command line:

```bash
pylint --load-plugins=pylint_google_style.import_module,pylint_google_style.docstring your_package/
```

## Checks

| Code | Symbol | Module | Guide | Flags |
| ---- | ------ | ------ | ----- | ----- |
| `C9001` | `import-symbol-not-module` | `import_module` | [2.2](https://google.github.io/styleguide/pyguide.html#22-imports) | A symbol was imported from a module; import the module instead. |
| `C9002` | `import-relative-name` | `relative_import` | [2.2](https://google.github.io/styleguide/pyguide.html#22-imports) | A relative import was used; use an absolute import instead. |
| `C9003` | `import-symbol-not-package` | `import_module` | [2.2](https://google.github.io/styleguide/pyguide.html#22-imports) | A symbol was imported from a top-level package; import the package. |
| `C9004` | `exception-name-suffix` | `exception_name` | [2.4](https://google.github.io/styleguide/pyguide.html#244-decision) | An Exception subclass is not named `...Error`. |
| `C9005` | `nested-function-no-closure` | `nested_function` | [2.6](https://google.github.io/styleguide/pyguide.html#264-decision) | A nested function or class closes over no local value (test modules exempt). |
| `C9006` | `complex-comprehension` | `comprehension` | [2.7](https://google.github.io/styleguide/pyguide.html#274-decision) | A comprehension has several `for` clauses or filters. |
| `C9007` | `non-default-iterator` | `default_iterator` | [2.8](https://google.github.io/styleguide/pyguide.html#284-decision) | Iterating or testing membership through `.keys()` / `.readlines()`. |
| `C9008` | `multiline-lambda` | `lambda_function` | [2.10](https://google.github.io/styleguide/pyguide.html#2104-decision) | A lambda spans several lines. |
| `C9009` | `lambda-for-operator` | `lambda_function` | [2.10](https://google.github.io/styleguide/pyguide.html#2104-decision) | A lambda only applies an operator (`lambda a, b: a * b`). |
| `C9010` | `map-filter-lambda` | `lambda_function` | [2.10](https://google.github.io/styleguide/pyguide.html#2104-decision) | `map()` / `filter()` with a lambda. |
| `C9011` | `conditional-expression-layout` | `conditional_expression` | [2.11](https://google.github.io/styleguide/pyguide.html#2114-decision) | A conditional expression portion spans lines, or the line breaks after `if` / `else`. |
| `C9012` | `trivial-property` | `accessor` | [2.13](https://google.github.io/styleguide/pyguide.html#2134-decision) | A property and setter only get and set `self._x`. |
| `C9013` | `trivial-accessors` | `accessor` | [3.15](https://google.github.io/styleguide/pyguide.html#315-getters-and-setters) | A `get_x` / `set_x` pair only reads and writes `self._x`. |
| `C9014` | `len-for-emptiness` | `implicit_false` | [2.14](https://google.github.io/styleguide/pyguide.html#2144-decision) | `len(seq)` as a condition or compared with 0 or 1. |
| `C9015` | `staticmethod-used` | `decorator` | [2.17](https://google.github.io/styleguide/pyguide.html#2174-decision) | `staticmethod`. |
| `C9016` | `missing-public-annotation` | `type_annotation` | [2.21](https://google.github.io/styleguide/pyguide.html#2214-decision) | A public function or method lacks parameter or return annotations. |
| `C9017` | `implicit-optional` | `type_annotation` | [3.19.5](https://google.github.io/styleguide/pyguide.html#3195-nonetype) | A parameter defaults to `None` but its annotation does not admit `None`. |
| `C9018` | `bare-type-alias` | `type_alias` | [3.19.6](https://google.github.io/styleguide/pyguide.html#3196-type-aliases) | A module-level type alias without `type` or `TypeAlias`. |
| `C9019` | `module-member-alias` | `type_alias` | [3.19.6](https://google.github.io/styleguide/pyguide.html#3196-type-aliases) | `name = module.name` standing in for a from-import of a symbol. |
| `C9020` | `typevar-name` | `type_alias` | [3.19.10](https://google.github.io/styleguide/pyguide.html#31910-type-variables) | A short type variable name that is public, constrained or bound. |
| `C9021` | `typing-text` | `type_alias` | [3.19.11](https://google.github.io/styleguide/pyguide.html#31911-string-types) | `typing.Text`. |
| `C9022` | `bare-generic-annotation` | `type_annotation` | [3.19.15](https://google.github.io/styleguide/pyguide.html#31915-generics) | A generic in a signature without type parameters (`Sequence`, `dict`). |
| `C9031` | `shebang` | `shebang` | [3.7](https://google.github.io/styleguide/pyguide.html#37-shebang-line) | A `#!` other than python3, or in a module without a `__main__` guard. |
| `C9032` | `docstring-summary` | `docstring` | [3.8.1](https://google.github.io/styleguide/pyguide.html#381-docstrings) | A docstring summary that wraps or does not end in `.` `?` `!`. |
| `C9033` | `docstring-missing-returns` | `docstring` | [3.8.3](https://google.github.io/styleguide/pyguide.html#383-functions-and-methods) | A docstring with sections but no `Returns:` for a function that returns a value. |
| `C9034` | `docstring-generator-returns` | `docstring` | [2.9](https://google.github.io/styleguide/pyguide.html#294-decision) | A generator documented with `Returns:` instead of `Yields:` (context managers exempt). |
| `C9035` | `property-docstring-style` | `docstring` | [3.8.3](https://google.github.io/styleguide/pyguide.html#383-functions-and-methods) | A property docstring starting with `Returns` / `Gets`. |
| `C9036` | `override-missing-docstring` | `class_docstring` | [3.8.3.1](https://google.github.io/styleguide/pyguide.html#3831-overridden-methods) | An overriding method with neither a docstring nor `@override` (test modules exempt). |
| `C9037` | `missing-attribute-doc` | `class_docstring` | [3.8.4](https://google.github.io/styleguide/pyguide.html#384-classes) | A class `Attributes:` section missing a public attribute. |
| `C9038` | `class-docstring-summary` | `class_docstring` | [3.8.4](https://google.github.io/styleguide/pyguide.html#384-classes) | A class summary starting `Class that...`, or an exception's `Raised when...`. |
| `C9040` | `todo-format` | `comment` | [3.12](https://google.github.io/styleguide/pyguide.html#312-todo-comments) | A TODO not written `# TODO(link): text`, or whose context names a person. |
| `C9041` | `type-comment` | `comment` | [3.19.8](https://google.github.io/styleguide/pyguide.html#3198-typing-variables) | A `# type: <type>` comment. |
| `C9042` | `string-plus-format` | `string_format` | [3.10](https://google.github.io/styleguide/pyguide.html#310-strings) | A string formatted with `+` (three or more operands mixing literals and values). |
| `C9043` | `string-accumulation-in-loop` | `string_format` | [3.10](https://google.github.io/styleguide/pyguide.html#310-strings) | A string accumulated with `+=` in a loop. |
| `C9044` | `triple-single-quotes` | `string_format` | [3.10](https://google.github.io/styleguide/pyguide.html#310-strings) | `'''` strings in a file that does not use `'` for strings. |
| `C9045` | `unmanaged-open` | `resource` | [3.11](https://google.github.io/styleguide/pyguide.html#311-files-sockets-and-similar-stateful-resources) | `open()` outside `with`, `contextlib.closing`, a `return` or an explicit `close()`. |
| `C9047` | `multiple-names-in-from-import` | `import_format` | [3.13](https://google.github.io/styleguide/pyguide.html#313-imports-formatting) | Several names in one from-import (typing and collections.abc exempt). |
| `C9048` | `single-char-name` | `naming` | [3.16.1](https://google.github.io/styleguide/pyguide.html#3161-names-to-avoid) | A single-character function, class, parameter or module variable name. |
| `C9049` | `name-mangling` | `naming` | [3.16.2](https://google.github.io/styleguide/pyguide.html#3162-naming-conventions) | A name-mangled `__private` attribute or method. |
| `C9050` | `main-guard` | `main_guard` | [3.17](https://google.github.io/styleguide/pyguide.html#317-main) | `main()` called outside a `__main__` guard, or logic beyond a call inside the guard. |
| `W9001` | `import-module-unresolvable` | `import_module` | [2.2](https://google.github.io/styleguide/pyguide.html#22-imports) | The parent module could not be resolved, so the import was not checked. |

`__init__.py` files are exempt from the `import_module` checks, since
re-exporting symbols there is idiomatic.

Layout rules that `ruff format` and ruff's isort rule already enforce have no
checker here (the gaps in the message ids are those dropped checkers): line
continuation and trailing commas (3.2, 3.4.1), blank lines (3.5), whitespace
(3.6), comment spacing (3.8.5) and import order (3.13).  Run `ruff format`
and `ruff check --select I001` alongside these plugins; to match the guide's
import order and keep ruff from merging from-imports, set:

```toml
[tool.ruff.lint.isort]
force-sort-within-sections = true
force-single-line = true
single-line-exclusions = ["typing", "collections.abc"]
```

### Example

```python
# flagged (C9001): symbol imported from a module
from os.path import join

# preferred
from os import path

path.join(...)
```

```python
# flagged (C9002): relative import
from ..utils import helper

# preferred
from mypackage.utils import helper
```

## Configuration

The `import-module` checker accepts additional modules to exempt from the
symbol-vs-module rule (on top of the built-in exemptions for typing-related
modules such as `typing`, `typing_extensions`, `collections.abc`, and
`__future__`):

```ini
[IMPORT-MODULE]
import-module-exceptions =
    numpy,
    pandas
```

## Development

```bash
uv sync
uv run pytest                       # run tests
uv run ruff check .                 # lint
uv run ruff format --check .        # formatting
```

The repo is a uv workspace.  `packages/gpyguide-review` holds an agent code
reviewer for the style guide; see its
[README](packages/gpyguide-review/README.md).

### Changelog

[`CHANGELOG.md`](CHANGELOG.md) is assembled by
[towncrier](https://towncrier.readthedocs.io/); never edit it by hand.  A PR
that changes the published package (non-test code under
`src/pylint_google_style/`, or the runtime requirements in `[project]`) adds
one fragment per change to `changelog.d/`, named `<PR>.<type>.md`:

```bash
uv run towncrier create 12.fixed.md --content "Describe the change for users."
```

The types follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/):
`added`, `changed`, `deprecated`, `removed`, `fixed`, `security`.  Without a
PR number yet, use `+<anything>.<type>.md`.  The `Changelog` check fails a PR
that changes the package without a fragment; label it `no-changelog` to skip
the check.

### Releasing

While `changelog.d/` holds fragments, the `Release PR` workflow keeps one open
PR, `Release X.Y.Z`, from the bot branch `release/next`.  On every push to
`main` it rebuilds that branch from `main`: it bumps the version (minor for
`added`, `changed` or `removed`; patch otherwise), runs `towncrier build`
(which writes the `CHANGELOG.md` section and deletes the fragments), and
approves the PR's CI runs, which GitHub holds for approval on a PR opened with
`GITHUB_TOKEN`.  The PR body shows the new changelog section.  With no fragments left, it closes the PR.
Do not push to `release/next`; it is overwritten.

To release, merge the release PR.  The `Publish to PyPI` workflow sees the
version change on `main`, creates tag `vX.Y.Z` and the GitHub Release from the
`CHANGELOG.md` section, and uploads to PyPI.  Publishing a GitHub Release by
hand still uploads that tag to PyPI.

The workflow needs the repository setting "Allow GitHub Actions to create and
approve pull requests" (Settings, Actions, General, Workflow permissions).

## License

[MIT](LICENSE) © Zhitao Gong
