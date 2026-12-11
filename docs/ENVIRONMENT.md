# Environment

## Machine

| Property | Value |
|---|---|
| CPU | 2 cores (aarch64) |
| RAM | 7.6 GiB |
| Disk | ~90 GB free |
| GPU | None |
| OS | Amazon Linux 2023 (Linux 6.18.65) |
| Shared with | Two other builds (shared lock at `/tmp/heavy-jobs.lock`) |

## Software

| Tool | Version | Notes |
|---|---|---|
| Python | 3.12.16 (via uv) | `.venv` created with `uv venv --python 3.12` |
| Node.js | v22.23.5 | Pre-installed |
| uv | Pre-installed at `~/.local/bin/uv` | |
| Chromium | Playwright-managed | Software rendering via SwiftShader |

## System Libraries Installed for Chromium

```
sudo dnf install -y nss atk at-spi2-atk cups-libs libdrm libxkbcommon \
    libXcomposite libXdamage libXrandr mesa-libgbm pango alsa-lib cairo
```

## Reachability

| Service | Status | Checked |
|---|---|---|
| Wikipedia API (`en.wikipedia.org/w/api.php`) | OK (HTTP 200) | Phase 0 |
| npm registry (`registry.npmjs.org`) | OK (HTTP 200) | Phase 0 |
| PyPI (`pypi.org`) | OK (HTTP 200) | Phase 0 |

## WebGL / Chromium Status

| Check | Status | Notes |
|---|---|---|
| Chromium launch | OK | `--use-angle=swiftshader --enable-unsafe-swiftshader --no-sandbox` |
| WebGL rendering | OK | Verified with SwiftShader, 8 visual check screenshots |
| Screenshot capture | OK | JPEG via Playwright (1280×800) |

## Pinned Dependencies

See `pyproject.toml` for exact Python pins and `site/vendor/three/VERSION` for three.js (v0.187.0).
