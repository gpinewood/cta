import os
import sys
import time
import logging
from logging.handlers import RotatingFileHandler
from dotenv import load_dotenv
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- Configuration ---
def load_config():
    """Load configuration from .env file and validate paths."""
    # Look for .env in the same directory as the script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dotenv_path = os.path.join(script_dir, '.env')

    if not os.path.exists(dotenv_path):
        # If not found, check the parent directory (config_examples)
        dotenv_path = os.path.join(os.path.dirname(script_dir), 'config_examples', '.env.example')
        if not os.path.exists(dotenv_path):
             raise FileNotFoundError("Configuration file (.env) not found.")
        print(f"Warning: .env file not found. Using example config from {dotenv_path}")
        # In a real scenario, you would copy .env.example to .env and fill it.
        # For this script, we'll proceed with the example, but log a clear warning.

    load_dotenv(dotenv_path)

    config = {
        "PROJECT_ROOT": os.getenv("PROJECT_ROOT"),
        "SOURCE_DRIVE": os.getenv("SOURCE_DRIVE"),
        "INBOX_DIR": os.getenv("INBOX_DIR"),
        "WATCHED_DIR": os.getenv("WATCHED_DIR"),
        "EXPORT_DIR": os.getenv("EXPORT_DIR"),
        "RCLONE_REMOTE": os.getenv("RCLONE_REMOTE"),
        "RCLONE_DEST_PATH": os.getenv("RCLONE_DEST_PATH"),
        "LOG_FILE": os.getenv("LOG_FILE"),
        "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO"),
    }

    # Basic validation
    if not all([config["PROJECT_ROOT"], config["SOURCE_DRIVE"], config["INBOX_DIR"], config["WATCHED_DIR"], config["EXPORT_DIR"]]):
        raise ValueError("One or more required directory paths are missing in the configuration.")

    # Ensure directories exist
    for key in ["INBOX_DIR", "WATCHED_DIR", "EXPORT_DIR"]:
        path = config[key]
        if not os.path.exists(path):
            print(f"Creating directory: {path}")
            os.makedirs(path)

    return config

# --- Logging ---
def setup_logging(log_file, log_level):
    """Set up logging to file and console."""
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            RotatingFileHandler(log_file, maxBytes=10*1024*1024, backupCount=5),
            logging.StreamHandler(sys.stdout)
        ]
    )
    logging.info("Logging initialized.")


import shutil
import subprocess

# --- File Operations ---
def find_dcim_folder(source_drive):
    """Scans the source drive for a DCIM folder."""
    for root, dirs, _ in os.walk(source_drive):
        if "DCIM" in dirs:
            return os.path.join(root, "DCIM")
    return None

def process_source_drive(config):
    """Copies photos from source to INBOX, then moves to WATCHED."""
    source_drive = config["SOURCE_DRIVE"]
    inbox_dir = config["INBOX_DIR"]
    watched_dir = config["WATCHED_DIR"]

    logging.info(f"Processing source drive: {source_drive}")
    dcim_path = find_dcim_folder(source_drive)

    if not dcim_path:
        logging.warning("No DCIM folder found on the source drive.")
        return

    logging.info(f"Found DCIM folder: {dcim_path}")
    image_extensions = ('.jpg', '.jpeg', '.cr2', '.arw', '.nef', '.dng', '.raf')

    for root, _, files in os.walk(dcim_path):
        for file in files:
            if file.lower().endswith(image_extensions):
                src_file_path = os.path.join(root, file)
                dest_inbox_path = os.path.join(inbox_dir, file)

                if not os.path.exists(dest_inbox_path):
                    logging.info(f"Copying {src_file_path} to INBOX.")
                    shutil.copy2(src_file_path, dest_inbox_path)

                    # Move from INBOX to WATCHED folder for Lightroom
                    dest_watched_path = os.path.join(watched_dir, file)
                    logging.info(f"Moving {dest_inbox_path} to {dest_watched_path}.")
                    shutil.move(dest_inbox_path, dest_watched_path)
                else:
                    logging.debug(f"Skipping already processed file: {file}")

    logging.info("Finished processing source drive.")

def upload_exported_files(config):
    """Uploads files from the EXPORT folder to the cloud using rclone."""
    export_dir = config["EXPORT_DIR"]
    remote = config["RCLONE_REMOTE"]
    dest_path = config["RCLONE_DEST_PATH"]

    if not remote or not dest_path:
        logging.error("rclone remote or destination path not configured.")
        return

    command = [
        "rclone",
        "sync",
        export_dir,
        f"{remote}:{dest_path}",
        "--progress",
        "--log-level", "INFO"
    ]

    logging.info(f"Starting rclone sync to {remote}:{dest_path}")
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        logging.info("rclone sync completed successfully.")
        logging.debug(f"rclone stdout: {result.stdout}")
    except FileNotFoundError:
        logging.error("rclone command not found. Please ensure rclone is installed and in your PATH.")
    except subprocess.CalledProcessError as e:
        logging.error(f"rclone sync failed with exit code {e.returncode}.")
        logging.error(f"rclone stderr: {e.stderr}")


# --- Event Handlers ---
class SourceDriveHandler(FileSystemEventHandler):
    """Monitors the source drive for new files."""
    def __init__(self, config):
        self.config = config

    def on_any_event(self, event):
        # A simple way to trigger processing is on any event,
        # then letting the process_source_drive function handle idempotency.
        logging.info(f"Detected event on source drive: {event.src_path}. Triggering scan.")
        process_source_drive(self.config)


class ExportHandler(FileSystemEventHandler):
    """Monitors the EXPORT folder for new files to upload."""
    def __init__(self, config):
        self.config = config

    def on_created(self, event):
        if not event.is_directory:
            logging.info(f"New file detected in EXPORT folder: {event.src_path}. Triggering upload.")
            upload_exported_files(self.config)


# --- Main Orchestration ---
def main():
    """Main function to start the daemon."""
    try:
        config = load_config()
        setup_logging(config["LOG_FILE"], config["LOG_LEVEL"])
        logging.info("Lightroom Automation Daemon started.")
        logging.info(f"Monitoring source drive: {config['SOURCE_DRIVE']}")
        logging.info(f"Monitoring export directory: {config['EXPORT_DIR']}")

        # --- Initialize Observers ---
        observer = Observer()

        # Monitor export directory
        export_handler = ExportHandler(config)
        observer.schedule(export_handler, config["EXPORT_DIR"], recursive=False)

        observer.start()
        logging.info("Export directory observer started.")

        source_drive_monitored = False

        try:
            while True:
                source_drive_path = config["SOURCE_DRIVE"]
                if os.path.exists(source_drive_path):
                    if not source_drive_monitored:
                        logging.info(f"Source drive {source_drive_path} detected. Starting monitoring.")
                        # Process once on detection, in case files are already there
                        process_source_drive(config)

                        source_handler = SourceDriveHandler(config)
                        observer.schedule(source_handler, source_drive_path, recursive=True)
                        source_drive_monitored = True
                        logging.info(f"Source drive observer scheduled for {source_drive_path}.")
                else:
                    if source_drive_monitored:
                        logging.warning(f"Source drive {source_drive_path} disconnected. Stopping monitoring.")
                        # The observer will stop on its own if the path is removed, but we reset our state.
                        observer.unschedule_all()
                        # Re-schedule the export handler
                        observer.schedule(export_handler, config["EXPORT_DIR"], recursive=False)
                        source_drive_monitored = False

                time.sleep(10) # Check for the source drive every 10 seconds
        except KeyboardInterrupt:
            observer.stop()
            logging.info("Daemon stopped by user.")
        observer.join()

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Configuration Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logging.critical(f"An unexpected error occurred: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()