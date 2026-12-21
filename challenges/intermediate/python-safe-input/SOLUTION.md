# Maintainer notes

## Solution

-   `notes`, in `notes.py`: accept only names that are in the directory.

    ``` python
    def run(name: str) -> str:
        for note in NOTES.iterdir():
            if note.name == name and note.suffix == ".txt":
                return note.read_text()
        raise ValueError("no such note")
    ```

    Comparing `resolve()` with the directory works too, but not as text: the
    path of `notes-old` also begins with that of `notes`.
-   `greeting`, in `greeting.py`: replace the two placeholders, and treat
    everything else as text.

    ``` python
    def run(template: str) -> str:
        return template.replace("{user.name}", User("Sam").name).replace("{ticket}", "1042")
    ```

-   `calculator`, in `calculator.py`: let `ast` read the expression, and calculate
    only what is allowed.

    ``` python
    import ast
    import operator

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }


    def calculate(node: ast.expr) -> float:
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -calculate(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](calculate(node.left), calculate(node.right))
        raise ValueError("only numbers, + - * / and parentheses are allowed")


    def run(expression: str) -> str:
        if len(expression) > 200:
            raise ValueError("this is too long")
        try:
            return str(calculate(ast.parse(expression, mode="eval").body))
        except (SyntaxError, ArithmeticError):
            raise ValueError("this is not a sum") from None
    ```

    `eval` without built-in functions is not enough: `().__class__` still leads to
    every class of the program. `True` is a kind of number in Python, so the type
    is compared exactly.

The check starts its own copy of the application, so it always uses the saved
files.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. The
application listens only inside the container and uses only Python itself.
Running code through the calculator gives players nothing beyond the shell that
they already have. The key and the notes are made up. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
