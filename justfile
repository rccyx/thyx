python_sources := "thyx tests .github/scripts"
python_tools := "uv run --locked"

alias f := format
alias fc := format-check
alias l := lint
alias t := test
alias i := install
alias u := uninstall
alias p := preview

format:
    qmlformat -i src/*.qml
    {{python_tools}} ruff format {{python_sources}}

@format-check:
    for file in src/*.qml; do qmlformat "$file" | diff -u "$file" - || exit 1; done
    {{python_tools}} ruff format --check {{python_sources}}

lint:
    qmllint --max-warnings 0 src/*.qml
    {{python_tools}} ruff check {{python_sources}}
    {{python_tools}} mypy {{python_sources}}
    {{python_tools}} pylint --recursive=y {{python_sources}}

test:
    {{python_tools}} python -B -m pytest

@install:
    uv run --isolated --locked --no-dev --python /usr/bin/python3 python -m thyx install

@uninstall:
    thyx uninstall

@preview:
    {{python_tools}} --no-dev python -m thyx preview
