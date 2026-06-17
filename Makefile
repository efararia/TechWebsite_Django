.PHONY: help install migrate run test clean shell createsuperuser makemigrations

help:
	@echo "Tech Blog - Django Project Commands"
	@echo "===================================="
	@echo "make install        - Install dependencies"
	@echo "make migrate        - Run database migrations"
	@echo "make makemigrations - Create new migrations"
	@echo "make run            - Run development server"
	@echo "make test           - Run tests"
	@echo "make shell          - Open Django shell"
	@echo "make createsuperuser- Create admin user"
	@echo "make clean          - Remove cache files"

install:
	pip install -r requirements/development.txt

migrate:
	python manage.py migrate

makemigrations:
	python manage.py makemigrations

run:
	python manage.py runserver

test:
	pytest

shell:
	python manage.py shell_plus

createsuperuser:
	python manage.py createsuperuser

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
