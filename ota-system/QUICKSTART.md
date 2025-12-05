# OTA System Quick Start Guide

Get your Pico set up with automatic GitHub Releases updates in 5 minutes.

## Prerequisites

- Raspberry Pi Pico with MicroPython installed
- GitHub account and `gh` CLI installed
- Basic familiarity with Git

## Step 1: Setup GitHub Repository

```bash
# Create a new repository for your project (one project = one repo)
mkdir my-project
cd my-project
git init
```

## Step 2: Create Your Application

```python
# main.py
import updater
import time

CHECK_INTERVAL = 3600  # 1 hour

def main_loop():
    print("App running...")
    time.sleep(5)

last_check = 0
while True:
    main_loop()
    
    if time.time() - last_check > CHECK_INTERVAL:
        updater.check_for_updates()
        last_check = time.time()
```

## Step 3: Copy Updater Files

Copy from this `ota-system` directory to your project:
```bash
cp /path/to/ota-system/updater.py .
cp /path/to/ota-system/boot.py .
```

## Step 4: Create GitHub Release

```bash
# Commit and tag
git add .
git commit -m "Initial version 1.0.0"
git tag 1.0.0
git push origin main --tags

# Create release with files as assets
# GitHub automatically generates SHA256 digests!
gh release create 1.0.0 \
  main.py \
  updater.py \
  --title "Version 1.0.0" \
  --notes "Initial release"
```

## Step 5: Deploy to Pico

Create these files on your Pico's root directory:

**boot.py** - Copy from ota-system/boot.py

**updater.py** - Copy from ota-system/updater.py

**version.json**:
```json
{
  "project": "my-project",
  "version": "1.0.0",
  "updated_at": 0,
  "source": {
    "repo": "yourusername/my-project",
    "token": ""
  }
}
```

**main.py** - Your application code

**config/** (optional) - Protected secrets directory

## Step 6: Test Update

Make a change to your code:
```bash
# Edit main.py
vim main.py

# Commit and tag
git add .
git commit -m "Version 1.1.0: Updated feature"
git tag 1.1.0
git push origin main --tags

# Create new release (checksums auto-generated!)
gh release create 1.1.0 \
  main.py \
  updater.py \
  --title "Version 1.1.0" \
  --notes "Updated feature"
```

Your Pico will automatically detect and install the update within the check interval!

**No manual checksum generation needed** - GitHub does it automatically!

## Troubleshooting

**"Failed to fetch latest release"**
- Make sure you've created a GitHub Release (not just a tag)
- Check releases with: `gh release list`
- Verify release has uploaded assets

**"Release has no assets"**
- Upload files to the release (use `gh release upload` or web interface)
- GitHub must have at least one asset to generate digests

**"GitHub API rate limit"**
- Add a GitHub personal access token to version.json
- Increase CHECK_INTERVAL to check less frequently

## Directory Structure Summary

```
Pico filesystem:
/
├── boot.py          (from ota-system)
├── updater.py       (from ota-system)
├── version.json     (create manually)
├── main.py          (your app)
└── config/          (optional, protected)

GitHub repo (my-project):
├── main.py          (your app)
├── updater.py       (from ota-system)
└── README.md

GitHub Releases:
└── 1.0.0 (tag)
    └── Assets (auto-digested by GitHub):
        ├── main.py
        └── updater.py
```

## Next Steps

- Read the full [README.md](README.md) for advanced features
- Add protected files to `updater.py` PROTECTED_FILES list
- Create `user_boot.py` for custom boot logic
- Set up GitHub Actions to automate tagging (future enhancement)

Happy updating! 🚀

