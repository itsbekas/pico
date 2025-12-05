# Changelog

## Version 2.0.0 - GitHub Releases Integration (October 2025)

### 🎉 Major Changes

**Switched from manual manifest.json to GitHub Releases with auto-generated digests**

Following GitHub's June 2025 release of [auto-generated digests for release assets](https://github.blog/changelog/2025-06-03-releases-now-expose-digests-for-release-assets/), the OTA system now leverages GitHub's cryptographically verified SHA256 checksums instead of manually generated manifests.

### ✅ Added

- GitHub Releases API integration (`_github_get_latest_release()`)
- Automatic digest extraction from release assets
- Support for `browser_download_url` asset downloads
- Direct download function (`_download_url()`)

### ❌ Removed

- `generate_manifest.py` - No longer needed!
- `manifest.example.json` - GitHub generates digests automatically
- Tag-based updates - Now uses Releases API
- `_github_get_tags()` function
- Manual checksum generation workflow

### 🔄 Changed

- `check_for_updates()` now queries `/releases/latest` instead of `/tags`
- Downloads from release assets instead of raw GitHub URLs
- Verifies against GitHub's immutable digests instead of user-generated checksums
- Simplified version detection (no more tag prefix filtering)
- Updated all documentation to reflect Releases workflow

### 📊 Stats

- **Code reduction**: 531 → 525 lines in `updater.py`
- **Files removed**: 2 (`generate_manifest.py`, `manifest.example.json`)
- **Manual steps eliminated**: No more checksum generation!
- **Security improvement**: Cryptographically verified by GitHub vs. user-generated

### 🚀 Benefits

1. **Zero manual checksum generation** - GitHub does it automatically
2. **More trustworthy** - GitHub's immutable, cryptographically verified digests
3. **Simpler workflow** - One command: `gh release create`
4. **Industry standard** - Using GitHub Releases as intended
5. **No extra tools** - No need for `generate_manifest.py`

### 📝 Migration Guide

**Old workflow:**
```bash
vim main.py
python3 generate_manifest.py main.py updater.py > manifest.json
git add . && git commit -m "v1.1.0"
git tag 1.1.0 && git push --tags
```

**New workflow:**
```bash
vim main.py
git add . && git commit -m "v1.1.0"
git tag 1.1.0 && git push --tags
gh release create 1.1.0 main.py updater.py --title "v1.1.0"
```

### ⚠️ Breaking Changes

- Devices must update to new `updater.py` to use Releases API
- Old tag-based updates will no longer work
- Must create GitHub Releases (not just tags) for new versions

### 🔗 References

- [GitHub Releases Digests Announcement](https://github.blog/changelog/2025-06-03-releases-now-expose-digests-for-release-assets/)
- [GitHub Releases API Documentation](https://docs.github.com/en/rest/releases)


