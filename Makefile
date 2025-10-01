.PHONY: install lint lint-fix test project build publish-dry package-install clean

install:
	poetry install

lint:
	poetry run ruff check .

lint-fix:
	poetry run ruff check . --fix

test:
	poetry run pytest -q

project:
	poetry run project

build:
	poetry build

publish-dry:
	poetry publish --dry-run

package-install:
	poetry run pip install -U dist/*.whl

clean:
	rm -rf __pycache__ .pytest_cache .ruff_cache *.egg-info dist build
