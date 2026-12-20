---
id: PYG-3.6-operator-whitespace
source: https://google.github.io/styleguide/pyguide.html#36-whitespace
kind: mechanical
check: C9030
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: surround assignment, comparison and augmented assignment
operators with exactly one space (no alignment); use no spaces around = for
keyword arguments and unannotated defaults, and spaces around = for
annotated defaults.

Bad:
    """Example code for one style rule."""

    def make_complex(real: float, imag: float=0.0) -> complex:
        """Returns the complex number with the given parts."""
        return complex(real = real, imag = imag)

Good:
    """Example code for one style rule."""

    def make_complex(real: float, imag: float = 0.0) -> complex:
        """Returns the complex number with the given parts."""
        return complex(real=real, imag=imag)
