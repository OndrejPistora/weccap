# WECCAP

An optical motion capture system designed for you use in wave tank experiments. Allows for recording 3d motion capture in 6DoF at 120hz. Data can be captured and exported to a simple CSV file for further analysis. This system is designed for use with an active IR tracker target and uses Sony PSEye cameras.

![weccap](https://github.com/user-attachments/assets/0842abf6-7959-4565-ba4a-3620f1d78960)

## Prerequisites

You will need a python and nodejs runtimes and package managers, the project is designed to use the package managers UV and yarn:

- [UV python package manager](https://github.com/astral-sh/uv)
- [Yarn](https://yarnpkg.com/)

## Installation

### Python backend

Download this fork of the PSEye driver: https://github.com/paddyobrien/pseyepy into a sibling folder to where you downloaded this project. This fork fixes the build on modern MacOS and adds a package definition file.

Install dependencies

```bash
uv pip sync
```

You can now start the backend with:

```bash
uv run --directory . -v server/index.py
```

This should install all dependencies and start the server. Check the output and the number of cameras found should be displayed.

### Webserver UI

In another terminal, start the UI. Change direction in `/ui` and run:

```bash
yarn install
```

```bash
cd ui
yarn run dev
```

## Development

Add package

```bash
uv add packagename
```

Install optional simulation packages

```bash
uv pip install .[simulation]
```

from lock

```bash
uv sync --extra simulation
```


Add package to simulation

```bash
uv add packagename --optional simulation
```

## How to use

_TODO_

## Credits

WECCAP make heavy use of code originally by https://github.com/jyjblrd/Low-Cost-Mocap

## AI notes

cursor - agents

in terminal:

```bash
cursor-agent
```

```bash
claude
```
