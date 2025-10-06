# Lightroom Automation

This project provides a fully automated solution for importing, processing, and uploading photos using Adobe Lightroom Classic.

## Components

* **Python Daemon**: A background service that monitors for new photos on connected devices (SD cards, cameras), copies them to a local `INBOX`, and then moves them to a `Watched Folder` for Lightroom to auto-import. It also monitors an `EXPORT` folder and uploads new images to a cloud storage provider using `rclone`.
* **Lightroom Plug-in**: A Lua-based plug-in for Lightroom Classic that automatically exports newly imported photos to the `EXPORT` folder.
* **Documentation**: Detailed instructions for setting up and using the entire solution.
* **Configuration Examples**: Sample configuration files for the Python daemon, `rclone`, and system services.

## Installation

For detailed setup instructions, please see the [Full Installation and Configuration Guide](./docs/INSTALLATION.md).

## Workflow

1. A camera or SD card is connected to the computer.
2. The Python daemon detects the new device and copies the photos to the `INBOX` folder.
3. The photos are moved to the `Watched Folder`.
4. Lightroom Classic's Auto Import feature detects the new photos, imports them into the catalog, and applies a predefined Develop Preset.
5. The Lightroom plug-in detects the newly imported photos and exports them to the `EXPORT` folder.
6. The Python daemon detects the new files in the `EXPORT` folder and uploads them to the configured cloud storage provider using `rclone`.