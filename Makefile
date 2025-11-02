up:
	docker compose up --build

down:
	docker compose down -v

migrate: 
	docker compose exec backend alembic upgrade head

revision:
	docker compose exec backend alembic revision --autogenerate -m "$(m)"

shell:
	docker compose exec backend bash