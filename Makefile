.PHONY: setup test test-django lint typecheck demos practice-01 practice-02 practice-03 practice-04 practice-05 django-run fastapi-run

PYTHON := .venv/bin/python
PYTEST := .venv/bin/pytest
RUFF := .venv/bin/ruff
MYPY := .venv/bin/mypy
UVICORN := .venv/bin/uvicorn

setup:
	uv venv --python 3.12
	uv pip install -e ".[dev]"
	$(PYTHON) 05_django_under_the_hood/manage.py migrate

test:
	$(PYTEST) -v
	$(PYTHON) 05_django_under_the_hood/manage.py test products.tests -v 2

test-django:
	$(PYTHON) 05_django_under_the_hood/manage.py test products.tests -v 2

lint:
	$(RUFF) check .
	$(MYPY) 01_core_for_js_devs 02_oop_and_python_internals 03_concurrency_and_async 04_applied_projects 06_production_backend_simulation/sim_api 06_production_backend_simulation/practice_05.py

typecheck:
	$(MYPY) 01_core_for_js_devs 02_oop_and_python_internals 03_concurrency_and_async 04_applied_projects 06_production_backend_simulation/sim_api 06_production_backend_simulation/practice_05.py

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

practice-04:
	$(PYTHON) 05_django_under_the_hood/manage.py test products.practice_tests -v 2

practice-05:
	$(PYTHON) 06_production_backend_simulation/practice_05.py

django-run:
	$(PYTHON) 05_django_under_the_hood/manage.py migrate
	$(PYTHON) 05_django_under_the_hood/manage.py runserver 8000

fastapi-run:
	$(UVICORN) sim_api.app:app --app-dir 06_production_backend_simulation --reload --port 8001
