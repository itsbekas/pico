"""
Optional user-defined boot hook
Rename this file to 'user_boot.py' to activate

This file is updateable via OTA and won't be protected.
Use it to add custom initialization logic without modifying boot.py
"""

def boot():
    """
    Called during boot.py, before main.py runs
    
    Use for:
    - Early hardware initialization
    - Custom LED patterns during boot
    - Network setup
    - Emergency/safe mode detection
    - Boot logging
    """
    pass
