 """
Over-The-Air (OTA) Update System for Raspberry Pi Pico
This module handles version checking, downloading, and applying updates.
"""

import json
import os
import machine
import time

try:
    import urequests as requests
except ImportError:
    import requests

# Configuration
UPDATE_PENDING_FILE = "update_pending.json"
VERSION_FILE = "version.json"
BACKUP_SUFFIX = ".bak"
NEW_SUFFIX = ".new"

# Files that should never be updated/overwritten
PROTECTED_FILES = [
    "boot.py",  # Immutable bootloader
    "config/wifi_secrets.py",
    "config/mqtt_secrets.py",
    "config/spotify_secrets.py",
]


def log(message):
    """Simple logging function"""
    timestamp = time.localtime()
    print(f"[OTA {timestamp[3]:02d}:{timestamp[4]:02d}:{timestamp[5]:02d}] {message}")


def file_exists(path):
    """Check if a file exists"""
    try:
        os.stat(path)
        return True
    except OSError:
        return False


def read_json(path):
    """Read and parse a JSON file"""
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except Exception as e:
        log(f"Failed to read {path}: {e}")
        return None


def write_json(path, data):
    """Write data to a JSON file"""
    try:
        with open(path, 'w') as f:
            json.dump(data, f)
        return True
    except Exception as e:
        log(f"Failed to write {path}: {e}")
        return False


def get_current_version():
    """Get the current version info"""
    version_data = read_json(VERSION_FILE)
    if version_data:
        return version_data.get("version", "unknown"), version_data.get("project", "unknown")
    return "unknown", "unknown"


def calculate_checksum(filepath):
    """Calculate simple checksum for a file"""
    try:
        import hashlib
        with open(filepath, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
    except ImportError:
        # Fallback if hashlib not available
        checksum = 0
        with open(filepath, 'rb') as f:
            while True:
                chunk = f.read(1024)
                if not chunk:
                    break
                checksum = (checksum + sum(chunk)) & 0xFFFFFFFF
        return f"{checksum:08x}"


def download_file(url, destination):
    """Download a file from URL to destination"""
    try:
        log(f"Downloading {url} -> {destination}")
        response = requests.get(url)
        
        if response.status_code != 200:
            log(f"Download failed: HTTP {response.status_code}")
            return False
        
        with open(destination, 'wb') as f:
            f.write(response.content)
        
        response.close()
        log(f"Downloaded {destination}")
        return True
    except Exception as e:
        log(f"Download error: {e}")
        return False


def verify_file(filepath, expected_checksum):
    """Verify a file's checksum"""
    if not file_exists(filepath):
        return False
    
    actual_checksum = calculate_checksum(filepath)
    matches = actual_checksum == expected_checksum
    
    if not matches:
        log(f"Checksum mismatch for {filepath}")
        log(f"  Expected: {expected_checksum}")
        log(f"  Got:      {actual_checksum}")
    
    return matches


def is_protected(filepath):
    """Check if a file is protected from updates"""
    for protected in PROTECTED_FILES:
        if filepath == protected or filepath.endswith(protected):
            return True
    return False


def check_and_apply_updates():
    """Check for pending updates on boot and apply them"""
    if not file_exists(UPDATE_PENDING_FILE):
        return  # No updates pending
    
    log("=== Applying pending updates ===")
    
    update_info = read_json(UPDATE_PENDING_FILE)
    if not update_info:
        log("Failed to read update info")
        _cleanup_update_files()
        return
    
    files_to_update = update_info.get("files", [])
    new_version = update_info.get("version", "unknown")
    
    success_count = 0
    failed_files = []
    
    # Verify all .new files exist and have correct checksums
    log("Verifying downloaded files...")
    for file_info in files_to_update:
        filepath = file_info["path"]
        
        if is_protected(filepath):
            log(f"Skipping protected file: {filepath}")
            continue
        
        new_filepath = filepath + NEW_SUFFIX
        
        if not file_exists(new_filepath):
            log(f"Missing file: {new_filepath}")
            failed_files.append(filepath)
            continue
        
        if not verify_file(new_filepath, file_info["checksum"]):
            log(f"Verification failed: {filepath}")
            failed_files.append(filepath)
            continue
    
    if failed_files:
        log(f"Update aborted - {len(failed_files)} files failed verification")
        _cleanup_update_files()
        return
    
    # All files verified, proceed with update
    log("All files verified. Applying updates...")
    
    for file_info in files_to_update:
        filepath = file_info["path"]
        
        if is_protected(filepath):
            continue
        
        new_filepath = filepath + NEW_SUFFIX
        backup_filepath = filepath + BACKUP_SUFFIX
        
        # Backup existing file if it exists
        if file_exists(filepath):
            try:
                if file_exists(backup_filepath):
                    os.remove(backup_filepath)
                os.rename(filepath, backup_filepath)
                log(f"Backed up: {filepath}")
            except Exception as e:
                log(f"Backup failed for {filepath}: {e}")
                failed_files.append(filepath)
                continue
        
        # Move new file to active location
        try:
            os.rename(new_filepath, filepath)
            success_count += 1
            log(f"Updated: {filepath}")
        except Exception as e:
            log(f"Failed to update {filepath}: {e}")
            failed_files.append(filepath)
            # Try to restore backup
            if file_exists(backup_filepath):
                try:
                    os.rename(backup_filepath, filepath)
                    log(f"Restored backup: {filepath}")
                except:
                    pass
    
    # Update version file
    if success_count > 0:
        version_data = read_json(VERSION_FILE) or {}
        version_data["version"] = new_version
        version_data["updated_at"] = time.time()
        write_json(VERSION_FILE, version_data)
        log(f"=== Update complete: {success_count} files updated ===")
    
    # Cleanup
    _cleanup_update_files()
    
    # Clean up old backups after successful update
    if success_count > 0 and not failed_files:
        for file_info in files_to_update:
            backup_filepath = file_info["path"] + BACKUP_SUFFIX
            if file_exists(backup_filepath):
                try:
                    os.remove(backup_filepath)
                except:
                    pass


def _cleanup_update_files():
    """Remove update flag and any leftover .new files"""
    if file_exists(UPDATE_PENDING_FILE):
        try:
            os.remove(UPDATE_PENDING_FILE)
        except:
            pass


def _github_get_latest_release(repo, github_token=None):
    """Get latest release from GitHub API"""
    headers = {"Accept": "application/vnd.github.v3+json"}
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            response.close()
            return data
        else:
            log(f"GitHub API returned {response.status_code}")
            response.close()
            return None
    except Exception as e:
        log(f"GitHub API error: {e}")
        return None


def _download_url(url, github_token=None):
    """Download content from a URL"""
    headers = {}
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            content = response.content
            response.close()
            return content
        else:
            log(f"Download returned {response.status_code}")
            response.close()
            return None
    except Exception as e:
        log(f"Download error: {e}")
        return None


def _parse_version(version_string):
    """Parse version string like 'v1.2.3' or '1.2.3' to tuple (1, 2, 3)"""
    version_string = version_string.lstrip('v')
    try:
        return tuple(int(x) for x in version_string.split('.'))
    except:
        return (0, 0, 0)


def _compare_versions(v1, v2):
    """Compare two version strings. Returns: -1 if v1 < v2, 0 if equal, 1 if v1 > v2"""
    parsed_v1 = _parse_version(v1)
    parsed_v2 = _parse_version(v2)
    
    if parsed_v1 < parsed_v2:
        return -1
    elif parsed_v1 > parsed_v2:
        return 1
    else:
        return 0


def check_for_updates(check_interval_seconds=3600):
    """
    Check for updates and download if available.
    Call this periodically from your main application.
    
    Reads source configuration from version.json and handles updates accordingly.
    
    Args:
        check_interval_seconds: How often to check (default: 1 hour) - informational only
    
    Returns:
        True if update downloaded and reboot scheduled, False otherwise
    """
    version_data = read_json(VERSION_FILE)
    if not version_data:
        log("No version.json found")
        return False
    
    current_version = version_data.get("version", "unknown")
    current_project = version_data.get("project", "unknown")
    source = version_data.get("source", {})
    
    log(f"Checking for updates: {current_project} v{current_version}")
    
    try:
        return _check_github_updates(version_data, source)
    except Exception as e:
        log(f"Update check failed: {e}")
        return False


def _check_github_updates(version_data, source):
    """Check for updates from GitHub Releases"""
    current_version = version_data.get("version", "unknown")
    current_project = version_data.get("project", "unknown")
    
    repo = source.get("repo")
    github_token = source.get("token")
    
    if not repo:
        log("No GitHub repo specified in source")
        return False
    
    log(f"Checking GitHub Releases: {repo}")
    
    # Get latest release
    release = _github_get_latest_release(repo, github_token)
    if not release:
        log("Failed to fetch latest release from GitHub")
        return False
    
    # Parse version from tag_name
    tag_name = release.get("tag_name", "")
    if not tag_name:
        log("Release has no tag_name")
        return False
    
    # Strip common prefixes like 'v'
    latest_version = tag_name.lstrip('v')
    
    log(f"Latest release on GitHub: {latest_version} (tag: {tag_name})")
    
    if _compare_versions(latest_version, current_version) <= 0:
        log(f"Already on latest version: {current_version}")
        return False
    
    log(f"Update available: {current_version} -> {latest_version}")
    
    # Get assets from release
    assets = release.get("assets", [])
    if not assets:
        log("Release has no assets")
        return False
    
    # Convert assets to files list with GitHub-provided digests
    files_to_update = []
    for asset in assets:
        asset_name = asset.get("name", "")
        download_url = asset.get("browser_download_url", "")
        
        # Get digest (GitHub auto-generates SHA256)
        digest = asset.get("digest", {})
        checksum = digest.get("sha256", "")
        
        if not download_url or not checksum:
            log(f"Asset {asset_name} missing URL or digest")
            continue
        
        files_to_update.append({
            "path": asset_name,
            "url": download_url,
            "checksum": checksum
        })
    
    if not files_to_update:
        log("No valid assets with digests found in release")
        return False
    
    log(f"Downloading {len(files_to_update)} files from GitHub Release...")
    
    # Download all files
    downloaded_files = []
    for file_info in files_to_update:
        filepath = file_info["path"]
        download_url = file_info["url"]
        
        if is_protected(filepath):
            log(f"Skipping protected file: {filepath}")
            continue
        
        new_filepath = filepath + NEW_SUFFIX
        
        # Ensure directory exists
        dir_path = filepath.rsplit("/", 1)[0] if "/" in filepath else ""
        if dir_path:
            try:
                os.makedirs(dir_path)
            except:
                pass  # Directory might already exist
        
        # Download from release asset URL
        content = _download_url(download_url, github_token)
        if not content:
            log(f"Download failed: {filepath}")
            # Cleanup downloaded files
            for downloaded in downloaded_files:
                try:
                    os.remove(downloaded + NEW_SUFFIX)
                except:
                    pass
            return False
        
        # Write to file
        try:
            with open(new_filepath, 'wb') as f:
                f.write(content)
        except Exception as e:
            log(f"Failed to write {new_filepath}: {e}")
            # Cleanup
            for downloaded in downloaded_files:
                try:
                    os.remove(downloaded + NEW_SUFFIX)
                except:
                    pass
            return False
        
        # Verify checksum
        if not verify_file(new_filepath, file_info["checksum"]):
            log(f"Verification failed: {filepath}")
            # Cleanup
            for downloaded in downloaded_files:
                try:
                    os.remove(downloaded + NEW_SUFFIX)
                except:
                    pass
            return False
        
        downloaded_files.append(filepath)
    
    # Save update info
    update_info = {
        "version": latest_version,
        "files": files_to_update,
        "downloaded_at": time.time()
    }
    
    if not write_json(UPDATE_PENDING_FILE, update_info):
        log("Failed to write update pending file")
        return False
    
    log(f"Update ready. Rebooting to apply version {latest_version}...")
    time.sleep(2)  # Give time for logs to flush
    machine.reset()
    
    return True


def rollback_to_backup():
    """
    Emergency rollback function.
    Restores .bak files if something went wrong.
    """
    log("=== Performing rollback ===")
    
    restored = 0
    for root, dirs, files in os.walk("/"):
        for filename in files:
            if filename.endswith(BACKUP_SUFFIX):
                backup_path = root + "/" + filename if root != "/" else "/" + filename
                original_path = backup_path[:-len(BACKUP_SUFFIX)]
                
                try:
                    if file_exists(original_path):
                        os.remove(original_path)
                    os.rename(backup_path, original_path)
                    restored += 1
                    log(f"Restored: {original_path}")
                except Exception as e:
                    log(f"Failed to restore {original_path}: {e}")
    
    log(f"=== Rollback complete: {restored} files restored ===")
    
    # Clear any pending update
    _cleanup_update_files()


