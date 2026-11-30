# Connected Device Diagnostics

A personal, AI-assisted portfolio demo for structured troubleshooting of connected devices.

## What it demonstrates

- Breaks connectivity checks into link, address, gateway, internet, and telemetry stages.
- Suggests a next diagnostic step without treating one signal as a root-cause verdict.
- Produces a next-step hint from a staged connectivity snapshot.
- Uses synthetic sample data and runs fully offline.

The analyzer and fixtures are a fresh, generic demo. They do not connect to routers or cloud services and contain no employer source code, configuration, logs, or device data.

## Run the demo

Requires Python 3.9 or newer. No third-party packages are needed.

~~~sh
python3 demo/routecheck.py examples/snapshot.json
~~~

## Contents

- index.html and index-ru.html — GitHub Pages portfolio landing pages.
- demo/routecheck.py — offline JSON snapshot analyzer.
- examples/snapshot.json — synthetic sample input.

## Portfolio framing

This demo illustrates an AI-assisted workflow: use AI to explore implementation options, keep the problem definition explicit, and review the output before relying on it.

The demo illustrates generic connectivity checks with a synthetic fixture.

## Publishing

For a personal GitHub Pages site, create a repository named YOUR-USERNAME.github.io, replace YOUR NAME in both HTML files, then enable Pages from the repository root. No license is included in this draft; choose one only after confirming you can license everything in the repository.
