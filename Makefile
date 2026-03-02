PYTHON ?= python3

.PHONY: setup up-db down-db generate-data build analyze-experiments app demo test

setup:
	$(PYTHON) -m pip install -r requirements.txt

up-db:
	docker compose up -d postgres

generate-data:
	$(PYTHON) -m src.generate_data --output-dir data/raw --n-users 5000 --days 180 --seed 42

build:
	$(PYTHON) -m src.build --sql-dir sql --raw-dir data/raw

analyze-experiments:
	$(PYTHON) -m src.experiments.analyze --output-dir reports/experiment_readouts

app:
	PYTHONPATH=. streamlit run app/streamlit_app.py

test:
	pytest -q

demo: up-db generate-data build analyze-experiments
	@echo "Demo build complete. Run 'make app' to start the dashboard."

down-db:
	docker compose down
