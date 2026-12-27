.PHONY: setup test test-django lint demos practice-01 practice-02 practice-03 django-run

PYTHON := .venv/bin/python
PYTEST := .venv/bin/pytest
RUFF := .venv/bin/ruff

setup:
	uv venv --python 3.12
	uv pip install -e ".[dev]"
	$(PYTHON) 05_django_under_the_hood/manage.py migrate

test:
	$(PYTEST) -v
	$(PYTHON) 05_django_under_the_hood/manage.py test products -v 2

test-django:
	$(PYTHON) 05_django_under_the_hood/manage.py test products -v 2

lint:
	$(RUFF) check .

demos:
	$(PYTHON) 01_core_for_js_devs/01_types_mutability_gotchas.py
	$(PYTHON) 01_core_for_js_devs/02_collections_comprehensions.py
	$(PYTHON) 01_core_for_js_devs/03_functions_closures_eafp.py
	$(PYTHON) 02_oop_and_python_internals/01_bytecode_and_memory.py
	$(PYTHON) 02_oop_and_python_internals/02_data_model_and_descriptors.py
	$(PYTHON) 02_oop_and_python_internals/03_oop_mro_dataclasses.py
	$(PYTHON) 03_concurrency_and_async/01_gil_threads_vs_processes.py
	$(PYTHON) 03_concurrency_and_async/02_asyncio_vs_nodejs.py
	$(PYTHON) 03_concurrency_and_async/03_mini_event_loop.py
	$(PYTHON) 04_applied_projects/automation_pipeline.py
	$(PYTHON) 04_applied_projects/ml_fundamentals.py

practice-01:
	$(PYTHON) 01_core_for_js_devs/practice_01.py

practice-02:
	$(PYTHON) 02_oop_and_python_internals/practice_02.py

practice-03:
	$(PYTHON) 03_concurrency_and_async/practice_03.py

django-run:
	$(PYTHON) 05_django_under_the_hood/manage.py migrate
	$(PYTHON) 05_django_under_the_hood/manage.py runserver 8000
