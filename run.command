#!/bin/bash
cd "$(dirname "$0")"

venv_python="./.venv/bin/python"

if [ ! -x "$venv_python" ]; then
	echo "The project's Python 3.13 virtual environment is missing."
	echo "Create it with: python3.13 -m venv .venv"
	echo "Then install dependencies with: .venv/bin/python -m pip install -r requirements.txt"
	echo
	read -n 1 -s -r -p "Press any key to close..."
	exit 1
fi

if ! "$venv_python" -c 'import pygame, pygame.mixer, mutagen, numpy' >/dev/null 2>&1; then
	echo "The virtual environment is missing required audio dependencies."
	echo "Install them with: .venv/bin/python -m pip install -r requirements.txt"
	echo
	read -n 1 -s -r -p "Press any key to close..."
	exit 1
fi

"$venv_python" main.py

echo
read -n 1 -s -r -p "Press any key to close..."
