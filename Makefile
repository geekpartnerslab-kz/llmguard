.PHONY: install run dev test frontend docker clean

# Backend
install:
	cd backend && pip install -e ".[dev]"
	python -m spacy download ru_core_news_lg || true

run:
	cd backend && uvicorn llmguard.api.server:app --host 0.0.0.0 --port 8000 --reload

test:
	cd backend && python -m pytest tests/ -v

# Frontend
frontend-install:
	cd frontend && npm install

frontend:
	cd frontend && npm run dev

frontend-build:
	cd frontend && npm run build

# Docker
docker:
	docker-compose up --build

docker-down:
	docker-compose down

# Dev (both)
dev:
	@echo "Starting backend and frontend..."
	@make run &
	@make frontend

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf backend/data/llmguard.db
	rm -rf frontend/node_modules frontend/dist
