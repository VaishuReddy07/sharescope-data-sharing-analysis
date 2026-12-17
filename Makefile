.PHONY: install test build deck all clean

install:
	python -m pip install -e ".[dev]"
	npm install

test:
	python -m pytest -q

# openpyxl saves the formulas but not their results, so the workbook is opened and
# re-saved once with LibreOffice. Otherwise viewers that don't recalculate show blank cells.
build:
	python -m sharescope.cli --data data --out outputs
	@if command -v soffice >/dev/null; then \
		soffice --headless --convert-to xlsx --outdir outputs/recalc outputs/ShareScope_Decision_Matrix.xlsx && \
		mv outputs/recalc/ShareScope_Decision_Matrix.xlsx outputs/ && rmdir outputs/recalc; \
	else \
		echo "LibreOffice not found: the workbook will calculate when opened in Excel"; \
	fi

deck: build
	node deck/build_deck.js outputs/analysis.json outputs/ShareScope_Recommendation_Deck.pptx

all: test deck

clean:
	rm -rf outputs/* .pytest_cache
