# Makefile for Zinnia - run inside the virtual environment
# (see docs/development/environment.rst)
PYTHON ?= python

.PHONY: test coverage kwalitee audit metrics lock demo package docker clean

test:
	$(PYTHON) runtests.py --strict-warnings

coverage:
	$(PYTHON) -m coverage run runtests.py --strict-warnings
	$(PYTHON) -m coverage report

kwalitee:
	$(PYTHON) -m flake8 --show-source --statistics zinnia
	$(PYTHON) -m bandit -q -r zinnia -x zinnia/tests -c pyproject.toml

audit:
	$(PYTHON) -m pip_audit -r requirements/prod.txt --strict

metrics:
	$(PYTHON) tools/metrics.py . metrics.json

lock:
	tools/lock.sh

demo:
	DJANGO_DEBUG=1 DJANGO_SECRET_KEY=dev-only $(PYTHON) demo/manage.py migrate
	DJANGO_DEBUG=1 DJANGO_SECRET_KEY=dev-only $(PYTHON) demo/manage.py runserver

package:
	$(PYTHON) -m build

docker:
	docker build -t zinnia:latest .

clean:
	rm -rf build dist .coverage htmlcov *.egg-info
	find . -name '__pycache__' -prune -exec rm -rf {} +
