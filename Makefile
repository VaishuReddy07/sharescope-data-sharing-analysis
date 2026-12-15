.PHONY: install test build deck all clean

install:
	python -m pip install -e ".[dev]"
	npm install

test:
	python -m pytest -q

build:
	python -m sharescope.cli --data data --out outputs

deck: build
	node deck/build_deck.js outputs/analysis.json outputs/ShareScope_Recommendation_Deck.pptx

all: test deck

clean:
	rm -rf outputs/* .pytest_cache
