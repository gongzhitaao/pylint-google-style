---
id: PYG-3.8.3-raises-section
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: a docstring with sections lists in Raises: the exceptions callers
are expected to handle (I/O, network, lookup failures); exceptions raised only
when the caller misuses the API, such as ValueError or TypeError for a
violated precondition on an argument, are not listed.

Question: does a docstring with Args or Returns sections leave out an
exception, other than one for invalid arguments, that the function raises
for callers to handle?

Bad:
    """Example code for one style rule."""

    def download(url: str) -> bytes:
        """Downloads the body of url.

        Args:
            url: The address to download.

        Returns:
            The response body.
        """
        response = http_get(url)
        if response.status != 200:
            raise ConnectionError(f"Download failed: {url=} {response.status=}")
        return response.body

Good:
    """Example code for one style rule."""

    def download(url: str) -> bytes:
        """Downloads the body of url.

        Args:
            url: The address to download.

        Returns:
            The response body.

        Raises:
            ConnectionError: The server answered with an error status.
        """
        response = http_get(url)
        if response.status != 200:
            raise ConnectionError(f"Download failed: {url=} {response.status=}")
        return response.body
