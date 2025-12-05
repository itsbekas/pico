# Minimal, immutable bootloader for Raspberry Pi Pico
# This file should NEVER need updates - all update logic lives in updater.py

try:
    import updater
    updater.check_and_apply_updates()
except Exception as e:
    print(f"Update check failed: {e}")
    # Continue booting even if updater fails

# Optional: Run user-defined boot hook
# Create user_boot.py with a boot() function to extend boot behavior
try:
    import user_boot
    if hasattr(user_boot, 'boot'):
        user_boot.boot()
except ImportError:
    pass  # user_boot.py is optional
except Exception as e:
    print(f"User boot hook failed: {e}")

# MicroPython will automatically run main.py after boot.py completes
