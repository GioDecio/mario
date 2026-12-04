VIDEO ?=
API_URL ?= http://127.0.0.1:8000

.PHONY: run build

run:
	uv run fastapi dev src/mario/app.py

build:
	@test -n "$(VIDEO)" || { echo "usage: make build VIDEO=<id>"; exit 1; }
	curl --fail-with-body -X POST "$(API_URL)/transcript/$(VIDEO)"
