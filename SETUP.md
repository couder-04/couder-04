# How this profile works

`scripts/update_profile.py` runs daily from `.github/workflows/main.yml`. It uses only the Python standard library.

| File | Written by the script |
| --- | --- |
| `data/oss.json` | Public pull requests, stars and weekly contributions. [couder-04.github.io](https://couder-04.github.io) reads it too. |
| `assets/desk.svg` | The mountain desk (`scripts/scenes.py`) |
| `assets/ridgeline.svg` | The contribution ridgeline (`scripts/scenes.py`) |
| `README.md` | Only the part between the `oss:start` and `oss:end` markers |

Run it locally:

```bash
GITHUB_TOKEN=$(gh auth token) python3 scripts/update_profile.py
```

The search asks GitHub for public repositories only, so private pull requests never appear. The line about private team repositories is written by hand in `README.md`.

The workflow uses the built-in `GITHUB_TOKEN`. An `ACCESS_TOKEN` secret is optional and is tried first.
