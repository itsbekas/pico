# OTA (Over-The-Air) Update System for Raspberry Pi Pico

This directory contains the OTA update system for remotely updating MicroPython code on Raspberry Pi Pico devices using **GitHub** as the update source.

## Architecture

The system uses a two-stage boot process:

1. **`boot.py`** - Minimal, immutable bootloader (should never need updates)
2. **`updater.py`** - Update logic (can be updated remotely)
3. **`version.json`** - Current project, version, and source configuration

## Why GitHub Releases?

- **Auto-Generated Checksums** - GitHub automatically computes SHA256 digests for all release assets
- **Cryptographically Verified** - Checksums are immutable and trustworthy
- **No Manual Steps** - No manifest.json generation required
- **Free** - Public repositories cost nothing
- **Reliable** - GitHub's infrastructure handles availability
- **Standard Practice** - Using releases as intended for distribution

## How It Works

### Update Flow

1. Your app periodically calls `updater.check_for_updates()`
2. Queries GitHub Releases API for latest release
3. GitHub provides release assets with auto-generated SHA256 digests
4. If a new version is available:
   - Downloads all assets to `.new` versions
   - Verifies against GitHub's immutable digests
   - Writes an "update pending" flag
   - Reboots the device
5. On reboot, `boot.py` runs `updater.check_and_apply_updates()`:
   - Backs up current files to `.bak`
   - Swaps `.new` files to active
   - Updates `version.json`
   - Boots into the new version

### Protected Files

The following files are **never** updated to preserve device configuration:
- `boot.py` (immutable bootloader)
- `config/wifi_secrets.py`
- `config/mqtt_secrets.py`
- `config/spotify_secrets.py`

Add more to the `PROTECTED_FILES` list in `updater.py` as needed.

## Boot Hook (Optional)

If you need to add custom logic during the boot process **without modifying** `boot.py`, you can create a `user_boot.py` file with a `boot()` function:

```python
def boot():
    """Called during boot.py, before main.py runs"""
    # Early hardware initialization
    # Check for safe mode button
    # Custom LED patterns
    # Boot logging
    pass
```

The `user_boot.py` file is:
- **Optional** - `boot.py` works fine without it
- **Updateable** - Can be updated via OTA
- **Safe** - Errors won't prevent the device from booting
- **Simple** - Just one function to implement

See `user_boot_example.py` for implementation examples.

**Note:** MicroPython automatically runs `main.py` after `boot.py` completes, so you don't need to import it.

## Usage

### 1. Deploy to Pico

Copy these files to the root of your Pico's filesystem:
```
/boot.py
/updater.py
/version.json
/main.py  (your application)
```

### 2. Configure Version Info

Create `version.json` with your project details (see `version.example.json`):

```json
{
  "project": "water-plant-automatically",
  "version": "1.0.0",
  "updated_at": 0,
  "source": {
    "repo": "username/water-plant-automatically",
    "token": ""
  }
}
```

**Fields:**
- `repo`: GitHub repository in format "owner/repo" (one project per repo)
- `token`: GitHub personal access token for private repos or higher rate limits (optional)

**Note:** Each project should have its own repository. Use GitHub Releases for version distribution.

### 3. Add Update Checks to Your Application

In your `main.py` or project file (see `example_main.py`):

```python
import updater
import time

CHECK_INTERVAL = 3600  # Check every hour
last_update_check = 0

while True:
    # Your application logic here
    # ...
    
    # Periodic update check
    if time.time() - last_update_check > CHECK_INTERVAL:
        updater.check_for_updates()  # Reads config from version.json
        last_update_check = time.time()
    
    time.sleep(1)
```

### 4. Create GitHub Releases

#### Repository Structure

Each project gets its own repository:

```
water-plant-automatically/        (your repo)
├── main.py                       # Your application
├── updater.py                    # Updater (can be updated)
├── config.py                     # Other project files
└── README.md
```

#### Create Release with Assets

```bash
# Method 1: Using gh CLI (recommended)
git tag 1.0.0
git push origin 1.0.0

gh release create 1.0.0 \
  main.py \
  updater.py \
  --title "Version 1.0.0" \
  --notes "Initial release"

# Method 2: Using GitHub web interface
# 1. Go to your repo → Releases → Create new release
# 2. Choose tag (or create new): 1.0.0
# 3. Upload files: main.py, updater.py, etc.
# 4. Publish release
```

**GitHub automatically:**
- ✅ Computes SHA256 digests for each uploaded file
- ✅ Makes digests immutable and cryptographically verified
- ✅ Exposes digests via Releases API
- ✅ No manual checksum generation needed!

The Pico will:
1. Query GitHub Releases API for latest release
2. Download release assets
3. Verify against GitHub's auto-generated digests
4. Apply update

#### GitHub API Rate Limits

- **Without token**: 60 requests/hour per IP
- **With token**: 5000 requests/hour

For most use cases, no token is needed. Add one if you have many devices or frequent checks.

## Error Handling

### Automatic Rollback

If verification fails during download, the update is aborted and temporary files are cleaned up. The device continues running the current version.

### Manual Rollback

If the device boots but something is wrong, you can manually trigger a rollback:

```python
import updater
updater.rollback_to_backup()
```

This restores all `.bak` files to their original locations.

### Recovery

If updates fail repeatedly, you'll need to manually access the device and either:
1. Fix the issue and manually update files
2. Restore from backup files (`.bak` extension)
3. Re-flash the device with a known good version

## File Structure on Pico

```
/
├── boot.py                    # Immutable bootloader
├── updater.py                 # Update logic (updatable)
├── version.json               # Current version
├── update_pending.json        # Flag file (appears during updates)
├── user_boot.py               # Optional: Custom boot hooks (updatable)
├── main.py                    # Your application
├── main.py.bak               # Backup (after update)
├── config/                    # Protected config files
│   ├── wifi_secrets.py
│   └── mqtt_secrets.py
└── projects/
    └── water-plant-automatically/
        └── ...
```

## Security Considerations

**This is a basic implementation. For production:**

1. **Use HTTPS** - Prevent man-in-the-middle attacks
2. **Sign updates** - Verify updates are from trusted source
3. **Add authentication** - Require API keys or tokens
4. **Rate limiting** - Prevent DoS on update server
5. **Version pinning** - Allow devices to specify allowed version ranges

## Troubleshooting

### Device won't boot after update
- Connect via USB and check serial console for errors
- Look for `.bak` files and manually rename them back
- Reflash the device if necessary

### Updates not downloading
- Check network connectivity
- Verify server URL is correct and accessible
- Check server logs for errors
- Ensure device has sufficient storage space

### Checksums don't match
- Network corruption during download (retry)
- Server serving wrong files
- Check server's checksum calculation matches device's

## Logging

All update operations are logged to the console. Connect via USB serial to view logs:
```
[OTA 10:30:45] Checking for updates: water-plant-automatically v1.0.0
[OTA 10:30:46] Checking GitHub Releases: username/water-plant-automatically
[OTA 10:30:46] Latest release on GitHub: 1.1.0 (tag: 1.1.0)
[OTA 10:30:47] Update available: 1.0.0 -> 1.1.0
[OTA 10:30:47] Downloading 2 files from GitHub Release...
[OTA 10:30:48] Downloaded main.py
[OTA 10:30:49] Downloaded updater.py
[OTA 10:30:50] Update ready. Rebooting to apply version 1.1.0...
```

## GitHub Releases Workflow

Here's a complete workflow for managing updates via GitHub Releases:

### 1. Initial Setup

```bash
# Create your project repository
mkdir water-plant-automatically
cd water-plant-automatically
git init

# Create your application files
vim main.py
vim updater.py

# Commit
git add .
git commit -m "Initial version 1.0.0"
git tag 1.0.0
git push origin main --tags

# Create release with assets (GitHub auto-generates checksums!)
gh release create 1.0.0 \
  main.py \
  updater.py \
  --title "Version 1.0.0" \
  --notes "Initial release"
```

### 2. Making Updates

```bash
# Make your changes
vim main.py

# Commit and tag new version
git add .
git commit -m "Version 1.1.0: Fixed bug in sensor reading"
git tag 1.1.0
git push origin main --tags

# Create release with updated files
gh release create 1.1.0 \
  main.py \
  updater.py \
  --title "Version 1.1.0" \
  --notes "Fixed sensor reading bug"
```

**That's it!** GitHub automatically:
- Computes SHA256 checksums for each file
- Makes them available via API
- Verifies integrity

### 3. Pico Auto-Updates

The Pico will automatically:
1. Check for updates every hour (or your configured interval)
2. Query GitHub Releases API
3. Detect new release `1.1.0`
4. Download assets from release
5. Verify against GitHub's auto-generated digests
6. Reboot and apply the update

No manual checksum generation needed!

## Future Enhancements

- [ ] Differential updates (only changed files)
- [ ] Compressed downloads
- [ ] Update scheduling (install at specific time)
- [ ] Multiple rollback generations
- [ ] Update progress callbacks
- [ ] Cryptographic signatures
- [ ] A/B partition updates (zero-downtime)

## License

Part of the Raspberry Pi Pico project collection.


