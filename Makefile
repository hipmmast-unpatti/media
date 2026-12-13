.PHONY: setup css admin-config fixtures serve serve-demo build validate test check release-check

PYTHON := python3
ZOLA := .tools/zola
TAILWIND := .tools/tailwindcss
SITE_BASE_URL ?= http://127.0.0.1:1111/

setup:
	$(PYTHON) scripts/fetch_tools.py --with-actionlint
	@if [ -f scripts/fetch_cms.py ]; then $(PYTHON) scripts/fetch_cms.py; fi

css:
	@if [ -f tailwind.config.js ] && [ -f static/css/input.css ]; then \
		$(TAILWIND) -c tailwind.config.js -i static/css/input.css -o static/css/app.css --minify; \
	else \
		echo "Tailwind config/input not ready yet; skipping css."; \
	fi

admin-config:
	@if [ -f scripts/gen_admin_config.py ]; then $(PYTHON) scripts/gen_admin_config.py; fi

fixtures:
	@if [ -f scripts/make_fixtures.py ]; then \
		$(PYTHON) scripts/make_fixtures.py --profile empty; \
		$(PYTHON) scripts/make_fixtures.py --profile one; \
		$(PYTHON) scripts/make_fixtures.py --profile full; \
	fi

serve: admin-config
	$(ZOLA) serve

serve-demo: admin-config fixtures
	@echo "Preparing .build-full overlay for demo server..."
	rm -rf .build-full
	mkdir -p .build-full
	cp -a config.toml templates static .build-full/
	cp -a data .build-full/
	cp -a fixtures/dev-content/full/content .build-full/content
	$(PYTHON) scripts/gen_admin_config.py --root .build-full
	cd .build-full && ../$(ZOLA) serve

build: admin-config
	$(ZOLA) build --force --base-url "$(SITE_BASE_URL)" --output-dir public

validate:
	@if [ -f scripts/validate.py ]; then $(PYTHON) scripts/validate.py; fi

test:
	@if [ -d tests ]; then $(PYTHON) -m unittest discover -s tests -v; fi

check: admin-config validate test
	@if [ -f scripts/check_no_prototype.py ]; then $(PYTHON) scripts/check_no_prototype.py; fi
	@if [ -f scripts/fetch_cms.py ]; then $(PYTHON) scripts/fetch_cms.py --verify; fi
	@if [ -f tailwind.config.js ] && [ -f static/css/input.css ] && [ -f static/css/app.css ]; then \
		$(TAILWIND) -c tailwind.config.js -i static/css/input.css -o .tools/app.css.check --minify && \
		cmp -s static/css/app.css .tools/app.css.check || (echo "static/css/app.css is out of date; run make css" && exit 1); \
	fi
	@if [ -f config.toml ] && [ -d templates ] && [ -f templates/base.html ]; then \
		$(ZOLA) build --force --base-url "$(SITE_BASE_URL)" --output-dir public; \
		if [ -f scripts/check_output.py ]; then $(PYTHON) scripts/check_output.py --dir public --base-url "$(SITE_BASE_URL)"; fi; \
	fi
	@if [ -f scripts/make_fixtures.py ] && [ -d templates ] && [ -f templates/base.html ]; then \
		$(MAKE) fixtures; \
		for prof in empty one full; do \
			rm -rf .build-$$prof; \
			mkdir -p .build-$$prof; \
			cp -a config.toml templates static .build-$$prof/; \
			cp -a data .build-$$prof/; \
			cp -a fixtures/dev-content/$$prof/content .build-$$prof/content; \
			$(PYTHON) scripts/gen_admin_config.py --root .build-$$prof >/dev/null; \
			(cd .build-$$prof && ../$(ZOLA) build --force --base-url "$(SITE_BASE_URL)" --output-dir public); \
			if [ -f scripts/check_output.py ]; then $(PYTHON) scripts/check_output.py --dir .build-$$prof/public --base-url "$(SITE_BASE_URL)"; fi; \
		done; \
		rm -rf .build-subpath; \
		mkdir -p .build-subpath; \
		cp -a config.toml templates static .build-subpath/; \
		cp -a data .build-subpath/; \
		cp -a fixtures/dev-content/full/content .build-subpath/content; \
		$(PYTHON) scripts/gen_admin_config.py --root .build-subpath >/dev/null; \
		(cd .build-subpath && ../$(ZOLA) build --force --base-url "https://example.test/sub/" --output-dir public); \
		if [ -f scripts/check_output.py ]; then $(PYTHON) scripts/check_output.py --dir .build-subpath/public --base-url "https://example.test/sub/"; fi; \
	fi

release-check:
	$(PYTHON) scripts/validate.py --release
