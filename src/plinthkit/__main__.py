"""Allow ``python -m plinthkit`` as an alternative to the ``plinthkit`` command."""

from plinthkit.main import app

if __name__ == "__main__":
    app(prog_name="plinthkit")
