UV ?= uv

.PHONY: test lint format coin quiz relex build

test:
	$(UV) run pytest -q

lint:
	$(UV) run ruff check
	$(UV) run ruff format --check
	$(UV) run beepslang coin --check

format:
	$(UV) run ruff format
	$(UV) run ruff check --fix

# Regenerate every word form after changing anything in src/beepslang/data
coin:
	$(UV) run beepslang coin

quiz:
	$(UV) run beepslang quiz

relex:
	$(UV) run beepslang relex

build:
	$(UV) build --wheel

HUGO ?= hugo
SITE = site

.PHONY: export site serve

# Data and audio for the website, from the Python package
export:
	$(UV) run --locked beepslang export $(SITE)
	cp docs/PHONETICS.md $(SITE)/content/phonetics.md

site: export
	cd $(SITE) && npm ci --ignore-scripts --no-audit --no-fund && $(HUGO) --minify --gc

serve: export
	cd $(SITE) && $(HUGO) server
