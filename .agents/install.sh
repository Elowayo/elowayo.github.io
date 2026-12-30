#!/usr/bin/env bash
set -euo pipefail

# Copy legal documents from the sibling Elowa repository when mounted alongside.
if [ -d "../Elowa" ]; then
  mkdir -p content
  [ -f "../Elowa/Terms of Service.md" ] && cp -f "../Elowa/Terms of Service.md" content/terms-of-service.md
  [ -f "../Elowa/Privacy Policy.md" ] && cp -f "../Elowa/Privacy Policy.md" content/privacy-policy.md
  [ -f "../Elowa/Terms of Service.ko.md" ] && cp -f "../Elowa/Terms of Service.ko.md" content/terms-of-service.ko.md
  [ -f "../Elowa/Privacy Policy.ko.md" ] && cp -f "../Elowa/Privacy Policy.ko.md" content/privacy-policy.ko.md
fi

# Set up the Python virtual environment and install site build dependencies.
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
.venv/bin/pip install --quiet -r requirements.txt

# Build _site/ when legal documents are available.
if [ -f content/terms-of-service.md ] && [ -f content/privacy-policy.md ]; then
  .venv/bin/python tools/build.py
fi
