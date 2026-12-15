.PHONY: review collect render check test

review:
	python3 review/server.py --host 127.0.0.1 --port 8792

collect:
	python3 scripts/collect.py --days 14 --refresh-stars

render:
	python3 scripts/render_readme.py

check:
	python3 scripts/render_readme.py --check

test:
	python3 -m unittest discover -s tests -v
