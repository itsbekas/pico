# OTA System - Implementation Summary

## What We Built

A complete **GitHub Releases-based Over-The-Air (OTA) update system** for Raspberry Pi Pico running MicroPython.

## Key Features

✅ **GitHub Releases** - Uses GitHub's auto-generated SHA256 digests  
✅ **Zero Manual Steps** - No manifest.json generation required  
✅ **Cryptographically Verified** - GitHub's immutable checksums  
✅ **Automatic Updates** - Pico checks for and applies updates automatically  
✅ **Minimal Boot** - 23-line immutable `boot.py` that never needs updates  
✅ **Extensible** - Optional `user_boot.py` hook for custom logic  
✅ **Self-Updating** - Even `updater.py` itself can be updated  
✅ **Rollback Support** - Keeps backups and can revert if needed  
✅ **Simple** - One command to release, GitHub handles the rest  

## Files Created

### Core System Files (deploy to Pico)
- **`boot.py`** (23 lines) - Immutable bootloader
- **`updater.py`** (~500 lines) - Complete GitHub Releases OTA implementation
- **`version.json`** - Configuration (project, version, source)

### Helper Files
- **`example_main.py`** - Example application with update checks
- **`user_boot_example.py`** - Example custom boot hook

### Documentation
- **`README.md`** - Complete documentation
- **`QUICKSTART.md`** - 5-minute setup guide
- **`SUMMARY.md`** - This file
- **`version.example.json`** - Example version config

## How It Works

### Update Flow

```
1. main.py periodically calls check_for_updates()
   ↓
2. updater.py reads version.json for source config
   ↓
3. Queries GitHub Releases API for latest release
   ↓
4. GitHub returns release with assets + auto-generated SHA256 digests
   ↓
5. Compares versions, decides if update needed
   ↓
6. Downloads release assets from browser_download_url
   ↓
7. Verifies against GitHub's immutable digests
   ↓
8. Writes update_pending.json flag
   ↓
9. Reboots device
   ↓
10. boot.py runs updater.check_and_apply_updates()
   ↓
11. Swaps .new files to active, cleans up
   ↓
12. Boots into updated version
```

### Version Detection

Uses GitHub Releases with semantic versioning:

Example:
```
Release 1.0.0 with assets:
├── main.py (digest: abc123...)
└── updater.py (digest: def456...)

Release 1.1.0 with assets:
├── main.py (digest: 789ghi...)
└── updater.py (digest: jkl012...)
```

The system:
- Queries GitHub Releases API for `/releases/latest`
- Parses tag_name as semantic version (supports `1.2.3`, `v1.2.3`)
- Gets assets with GitHub's auto-generated SHA256 digests
- Downloads and verifies against immutable digests

## GitHub Repository Structure

Each project has its own repository with GitHub Releases:

```
water-plant-automatically/       (repo)
├── main.py
├── updater.py
└── README.md
    
    GitHub Releases:
    ├── 1.0.0
    │   ├── main.py (+ auto digest)
    │   └── updater.py (+ auto digest)
    └── 1.1.0
        ├── main.py (+ auto digest)
        └── updater.py (+ auto digest)

another-project/                 (repo)
├── main.py
└── README.md
    
    GitHub Releases:
    └── 1.0.0
        └── main.py (+ auto digest)
```

## Pico Filesystem Structure

```
/
├── boot.py                    # Immutable bootloader
├── updater.py                 # OTA logic (updatable)
├── version.json               # Project config
├── main.py                    # Your app (updatable)
├── user_boot.py               # Optional custom boot hook
├── update_pending.json        # Temporary flag during updates
├── *.bak                      # Backup files (auto-cleaned)
└── config/                    # Protected directory
    ├── wifi_secrets.py        # Never overwritten
    └── mqtt_secrets.py        # Never overwritten
```

## Usage Workflow

### First Time Setup

1. Copy `boot.py`, `updater.py` to Pico
2. Create `version.json` with GitHub repo info
3. Create your `main.py` with periodic update checks
4. Create protected `config/` directory for secrets

### Making Updates

1. Edit your code locally
2. Commit and tag:
   ```bash
   git add .
   git commit -m "Version X.Y.Z: Changes"
   git tag X.Y.Z
   git push origin main --tags
   ```
3. Create release:
   ```bash
   gh release create X.Y.Z main.py updater.py \
     --title "Version X.Y.Z" --notes "Changes"
   ```
4. GitHub auto-generates SHA256 digests
5. Pico auto-updates within check interval!

**No manual checksum generation needed!**

## Configuration Options

### version.json Fields

```json
{
  "project": "my-project",           // Project name
  "version": "1.0.0",                // Current version
  "updated_at": 0,                   // Timestamp of last update
  "source": {
    "repo": "user/my-project",       // GitHub repo (owner/name) - one project per repo
    "token": ""                      // GitHub token (optional)
  }
}
```

### Protected Files

Edit `PROTECTED_FILES` in `updater.py`:
```python
PROTECTED_FILES = [
    "boot.py",
    "config/wifi_secrets.py",
    "config/mqtt_secrets.py",
    # Add your protected files here
]
```

## GitHub API

### Endpoints Used

1. **Get Latest Release**: `GET /repos/{user}/{repo}/releases/latest`
   - Returns release info with `tag_name` and `assets[]`
   - Each asset includes auto-generated `digest.sha256`
   
2. **Download Assets**: Direct download from `browser_download_url`

### Rate Limits

- **Without token**: 60 requests/hour
- **With token**: 5000 requests/hour

For normal usage (checking once per hour), no token is needed.

### GitHub Auto-Generated Digests

As of June 2025, GitHub automatically computes SHA256 checksums for all release assets:
- Computed at upload time
- Immutable and cryptographically verified
- Available via Releases API
- [Learn more](https://github.blog/changelog/2025-06-03-releases-now-expose-digests-for-release-assets/)

## Security Considerations

### Current Implementation

✅ SHA256 checksum verification  
✅ Protected files list  
✅ Backup before applying updates  
✅ Atomic file swaps  

### For Production (TODO)

⚠️ Use HTTPS (GitHub already does this)  
⚠️ Add cryptographic signatures to verify publisher  
⚠️ Implement update rollback on boot failure  
⚠️ Add device authentication for private repos  

## Future Enhancements

- [ ] GitHub Actions workflow to auto-generate manifests
- [ ] Differential updates (only download changed files)
- [ ] Compressed file transfers
- [ ] Update scheduling (install at specific time)
- [ ] A/B partition updates (zero-downtime)
- [ ] Cryptographic signing and verification
- [ ] Web dashboard for monitoring devices
- [ ] Multi-device fleet management

## Why GitHub Releases?

| Feature | Benefit |
|---------|---------|
| **Auto-Generated Digests** | GitHub computes SHA256 checksums automatically |
| **Cryptographically Verified** | Immutable, trustworthy checksums |
| **Zero Manual Steps** | No manifest generation needed |
| **No Server Maintenance** | GitHub handles everything |
| **Free** | Public repos cost nothing |
| **Reliable** | GitHub's infrastructure |
| **Standard Practice** | Using releases as intended |
| **One Command Deploy** | `gh release create` and you're done |

See [QUICKSTART.md](QUICKSTART.md) to get started in 5 minutes.

