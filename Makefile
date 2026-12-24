help:
	@echo "###"
	@echo "# Build targets for Lekuk"
	@echo "###"
	@echo
	@echo "  make ufo:     Exports sources/design to the UFO masters in sources/"
	@echo "  make build:   Builds the fonts and places them in the fonts/ directory"
	@echo "  make test:    Runs the FontBakery universal checks on the built TTFs"
	@echo "  make images:  Renders documentation/specimen.png from the built fonts"
	@echo "  make brand:   Builds brand/assets and documentation/infographics (needs uv and rsvg-convert)"
	@echo

venv: venv/touchfile

venv/touchfile: requirements.txt
	test -d venv || python3 -m venv venv
	. venv/bin/activate; pip install -Ur requirements.txt
	touch venv/touchfile

ufo: venv
	. venv/bin/activate; python3 scripts/export_ufo.py

build: build.stamp

build.stamp: venv sources/config.yaml $(shell find sources -name '*.glif' -o -name '*.plist')
	rm -rf fonts
	. venv/bin/activate; gftools builder sources/config.yaml && touch build.stamp

images: venv build.stamp
	. venv/bin/activate; python3 scripts/specimen.py

clean:
	rm -rf venv fonts build.stamp
	find . -name "*.pyc" -delete

brand:
	uv run brand/build_brand.py

test: build.stamp
	. venv/bin/activate; mkdir -p out; fontbakery check-universal -l WARN --ghmarkdown out/fontbakery.md fonts/ttf/*.ttf

.PHONY: help venv ufo build test images clean brand
