.PHONY: start stop restart logs test lint lint-fix format alembic-revision alembic-upgrade

start:
	docker compose up --build

stop:
	docker compose down

restart:
	docker compose down
	docker compose up --build

logs:
	docker compose logs -f app

clean-hard: stop
	@echo "Removing all the containers and images..."
	docker compose down -v --rmi all

test:
	docker compose run --rm app pytest

lint:
	docker compose run --rm app ruff check .

lint-fix:
	docker compose run --rm app ruff check . --fix

format:
	docker compose run --rm app ruff format .

alembic-revision:
	docker compose run --rm app alembic revision --autogenerate -m "$(m)"

alembic-upgrade:
	docker compose run --rm app alembic upgrade head
