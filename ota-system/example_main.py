"""
Example main.py showing how to integrate OTA updates into your application
"""

import updater
import time
import machine

# ===== CONFIGURATION =====
# Update configuration is now in version.json
CHECK_INTERVAL = 3600  # Check for updates every hour (in seconds)

# ===== APPLICATION CODE =====

def setup():
    """Initialize your application"""
    print("Starting application...")
    # Setup GPIO, sensors, etc.
    pass

def main_loop():
    """Your main application logic"""
    # Example: Read sensors, control actuators, etc.
    print("App running...")
    time.sleep(5)

# ===== MAIN EXECUTION =====

def run():
    """Main entry point with update checking"""
    setup()
    
    last_update_check = 0
    
    while True:
        try:
            # Run your application logic
            main_loop()
            
            # Periodic update check
            current_time = time.time()
            if current_time - last_update_check > CHECK_INTERVAL:
                print("Checking for updates...")
                # This will reboot if update is available
                updater.check_for_updates()
                last_update_check = current_time
            
        except KeyboardInterrupt:
            print("Application stopped by user")
            break
        except Exception as e:
            print(f"Error in main loop: {e}")
            time.sleep(5)  # Wait before retrying

if __name__ == "__main__":
    run()


