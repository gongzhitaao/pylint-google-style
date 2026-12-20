---
id: PYG-2.19-power-features
source: https://google.github.io/styleguide/pyguide.html#219-power-features
kind: soft
check: llm
scope: {nodes: [function, class, module]}
severity: should-fix
status: experimental
---
Statement: avoid power features such as custom metaclasses, bytecode
access, on-the-fly compilation, dynamic inheritance, object reparenting,
import hacks, reflection (e.g. some uses of getattr()) and modification of
system internals; standard library uses (abc, dataclasses, enum) are fine.

Question: does the code use dynamic or reflective machinery where a plain
call, mapping or class would do?

Bad:
    def run(command, args):
        """Runs the named command."""
        return globals()["cmd_" + command](*args)

Good:
    _COMMANDS = {"build": cmd_build, "test": cmd_test}


    def run(command, args):
        """Runs the named command."""
        return _COMMANDS[command](*args)
