PREFIX ?= $(HOME)/.local
TEMPLATES := template-1.21.11 template-26.1.2 template-26.2 template-26.3
TEMPLATE_FILES := .gitattributes .github .gitignore LICENSE README.md build.gradle gradle.properties gradle gradlew gradlew.bat settings.gradle src

.PHONY: install test
install:
	install -d "$(DESTDIR)$(PREFIX)/bin" "$(DESTDIR)$(PREFIX)/share/mkmod"
	@set -e; for template in $(TEMPLATES); do \
		destination="$(DESTDIR)$(PREFIX)/share/mkmod/$$template"; \
		install -d "$$destination"; \
		(cd "$$template" && cp -R $(TEMPLATE_FILES) "$$destination/"); \
	done
	@set -e; if [ -d skills ]; then \
		destination="$(DESTDIR)$(PREFIX)/share/mkmod/skills"; \
		install -d "$$destination"; \
		for skill in skills/*/; do cp -R "$${skill%/}" "$$destination/"; done; \
	fi
	install -m 755 mkmod "$(DESTDIR)$(PREFIX)/bin/mkmod"

test:
	python3 -B -m unittest discover -s tests -v
