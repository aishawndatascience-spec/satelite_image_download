# Session Checkpoint — 21 Jun 2026

## What's installed on this Mac

| Tool | Location | How to use |
|------|----------|------------|
| Node.js v20.19.1 | `~/.local/nodejs/bin/` | `export PATH=$HOME/.local/nodejs/bin:$PATH` |
| npm | bundled with Node.js | same PATH |
| uv (Python tool) | `~/.local/bin/uv` | `export PATH=$HOME/.local/bin:$PATH` |
| Python 3.12.13 | managed by uv at `~/.local/share/uv/python/` | `uv run python3` |
| Gemini CLI | installed via npm | `gemini` (needs auth first) |
| Project deps | `satellite-imagery-downloader/.venv/` | `uv run python main.py ...` |

## Project state

- **Folder:** `/Users/mediapensosbudrichmond1982/Downloads/Code/open_code/gemini_cli/satellite-imagery-downloader/`
- **GitHub:** `https://github.com/aishawndatascience-spec/satelite_image_download` (branch `main` on remote, `master` locally)
- **Git PAT:** stored in `$GITHUB_TOKEN` — may be session-scoped
- **Dependencies:** installed via `uv pip install -r requirements.txt`
- **Last commit:** `4b4f251` — "Fix band names for Earth Search, add downsampling, improve display grid"

## To run a test tomorrow

```bash
# Activate tools
export PATH=$HOME/.local/nodejs/bin:$HOME/.local/bin:$PATH

# Go to project
cd ~/Downloads/Code/open_code/gemini_cli/satellite-imagery-downloader

# Run (1 scene, Sydney)
uv run python main.py -33.8568 151.2153 5 2024-01-01 2024-01-31 --max-results 1
```

## Known issues to pick up

1. **`plt.show()` blocks** — the matplotlib window pauses the script. Add `--no-display` flag.
2. **Band names** — Earth Search uses `red`/`green`/`blue` (not `B04`/`B03`/`B02`). Already fixed.
3. **Tile size** — full scene is ~10000×10000 px. Downsampling to 2000px added.
4. **Xcode CLT missing** — system `git`, `python3`, `pip3`, `cc` all blocked. Using workarounds (uv, isomorphic-git).
5. **`isomorphic-git`** — used for git operations via Node.js. Not a normal git binary.

## To commit & push changes

Use the isomorphic-git node script pattern (see `main.py` directory for the push pattern), or export `$GITHUB_TOKEN` and use the script from earlier session.
