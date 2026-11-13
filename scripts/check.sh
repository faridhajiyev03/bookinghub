#!/bin/bash
if [ ! -d "booking" ]; then
    echo "Run this script from the project root" >&2
    exit 1
fi
if [ ! -d ".venv" ]; then
    echo "Virtual environment .venv not found" >&2
    exit 1
fi
if grep -rqF "..." booking tests --include="*.py"; then
    echo "Found leftover ... in code" >&2
    exit 1
fi
if .venv/bin/python -m pytest -q; then
    echo "All checks passed"
    exit 0
else
    echo "Tests FAILED" >&2
    exit 1
fi
