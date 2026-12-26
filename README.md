# dotfiles

Personal dotfiles repository managed by a custom Python tool that keeps
configuration files in this repo and symlinks them into place.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)

## Overview

This is my personal dotfiles repository. `scripts/dots.py` handles adding
dotfiles to the repository, removing them again, and syncing symlinks from the
manifest file. The repository is expected to live at `~/dotfiles`.

## Features

- **Save dotfiles** — Move a file or folder into the repository and replace the
  originals with symlinks
- **Remove dotfiles** — Untrack a file, remove its symlink, and restore it to
  its original location (or delete it with `--delete`)
- **Sync from manifest** — Recreate all symlinks based on `manifest.json`
- **Batched folder add/remove** — Pass a directory to add or remove every
  tracked file under it
- **Zero dependencies** — Uses only the Python standard library
- **JSON manifest** — Tracks every managed file with its source and target path

## Prerequisites

- **Python 3.9 or higher**

## Installation

```bash
# Clone the repository to ~/dotfiles (the tool expects this location)
git clone https://github.com/yourusername/dotfiles.git ~/dotfiles

# Verify Python is available
python3 --version
```

## Usage

The examples below assume you run the script from `~/dotfiles`.

### Save a dotfile

Add a configuration file to the dotfiles repository:

```bash
python3 scripts/dots.py add ~/.bashrc
```

This will:

1. Move the file to `~/dotfiles/.bashrc`
2. Create a symbolic link at `~/.bashrc` pointing to the repository copy
3. Add an entry to `manifest.json`

To add every regular file in a directory:

```bash
python3 scripts/dots.py add ~/.config/waybar
```

### Remove a tracked file

Stop tracking a file and restore it to its original location:

```bash
python3 scripts/dots.py remove ~/.bashrc
```

This will:

1. Delete the symlink at the original location
2. Move the real file back from the repository to the original location
3. Remove the entry from `manifest.json`

Pass `--delete` to delete the file from the repository instead of restoring it:

```bash
python3 scripts/dots.py remove --delete ~/.bashrc
```

`remove` (alias `rm`) accepts either the original path (e.g. `~/.bashrc`) or
the repository path (e.g. `~/dotfiles/.bashrc`). Passing a directory removes
every tracked file under it. It refuses to overwrite a non-symlink file at the
target location.

### Sync from manifest

Recreate all symlinks based on the manifest:

```bash
python3 scripts/dots.py sync
```

This reads `manifest.json` and creates symlinks for all tracked files. Any
existing non-symlink file at a target path is backed up with a `.bak` extension
before the symlink is created.

### View help

```bash
python3 scripts/dots.py --help
python3 scripts/dots.py remove --help
```

## Project Structure

```text
dotfiles/
├── .config/          # Application configs (hypr, niri, nvim, zsh, ...)
├── .local/           # Local binaries and shared data
├── .pi/              # Agent config and skills
├── scripts/
│   └── dots.py       # Dotfiles manager (add / remove / sync)
├── manifest.json     # Maps repository source paths to home target paths
├── .bashrc           # Shell configuration
├── .aliasrc          # Shell aliases
└── .wezterm.lua      # WezTerm configuration
```

The older JBang/Java scripts (`scripts/dots.java`, `scripts/add.java`,
`scripts/sync.java`) are kept for reference but are not part of the current
workflow.

## How It Works

`manifest.json` is a JSON array of `{ "source", "target" }` entries. `source`
is the absolute path inside `~/dotfiles`; `target` is the path relative to the
home directory:

```json
[
  {
    "source": "/home/user/dotfiles/.bashrc",
    "target": ".bashrc"
  }
]
```

- **`add`**: Moves a file (or each file in a folder) into `~/dotfiles/`,
  creates a symlink at the original location, and records the mapping in
  `manifest.json`.
- **`remove` / `rm`**: Removes the symlink, moves the repository file back to
  its original location (or deletes it with `--delete`), and drops the manifest
  entry.
- **`sync`**: Reads the manifest and recreates all symlinks, backing up any
  existing non-symlink files with a `.bak` extension.
