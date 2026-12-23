.PHONY: install check lint test demo terraform docker

install:
	pip install -e ".[dev]"

lint:
	ruff check src tests
	ruff format --check src tests

test:
	pytest --cov --cov-report=term-missing

demo:
	fde demo examples/hr-policy-assistant

check: lint test demo

terraform:
	for c in aws gcp azure; do (cd deploy/terraform/$$c && terraform fmt -check && terraform init -backend=false -input=false >/dev/null && terraform validate && terraform test) || exit 1; done

docker:
	docker build -t fde-demo .
