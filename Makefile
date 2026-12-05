.PHONY: setup doctor baseline knowledge golden validate test ui

setup:
	uv sync
	uv tool install --python 3.12 "harbor==0.25.*"

baseline:
	uv run taskwright baseline

knowledge:
	uv run taskwright knowledge

golden:
	uv run taskwright golden

validate:
	uv run taskwright validate

test:
	uv run --group dev pytest -q

ui:
	uv run streamlit run src/taskwright/ui.py

doctor:
	uv run taskwright doctor
