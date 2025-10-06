# Full Installation and Configuration Guide

This guide provides step-by-step instructions to set up the entire Lightroom Automation workflow.

## Table of Contents
1.  [System Requirements](#system-requirements)
2.  [Step 1: Configure `rclone`](#step-1-configure-rclone)
3.  [Step 2: Configure Lightroom Classic](#step-2-configure-lightroom-classic)
    *   [A. Set up Folders](#a-set-up-folders)
    *   [B. Configure Auto Import](#b-configure-auto-import)
    *   [C. Create an Export Preset](#c-create-an-export-preset)
    *   [D. Install and Configure the Lua Plug-in](#d-install-and-configure-the-lua-plug-in)
4.  [Step 3: Install and Configure the Python Daemon](#step-3-install-and-configure-the-python-daemon)
5.  [Step 4: Set up the Automation Service](#step-4-set-up-the-automation-service)
    *   [On Linux (systemd + udev)](#on-linux-systemd--udev)
    *   [On macOS (launchd)](#on-macos-launchd)
    *   [On Windows (Task Scheduler)](#on-windows-task-scheduler)
6.  [Usage](#usage)

---

## System Requirements
- **Adobe Lightroom Classic**: Version 10.0 or newer.
- **Python**: Version 3.6 or newer.
- **rclone**: The latest version, installed and accessible from the command line.
- **Administrative access** to your computer to install services and udev rules (if on Linux).

---

## Step 1: Configure `rclone`
The Python daemon uses `rclone` to upload files to your cloud storage provider. You must first install and configure `rclone`.

1.  **Install `rclone`**: Follow the official instructions at [rclone.org/install/](https://rclone.org/install/).

2.  **Configure a Remote**: You need to create a "remote" for your cloud provider (e.g., Google Drive, Dropbox, OneDrive, etc.).
    *   Open your terminal or command prompt.
    *   Run the command: `rclone config`
    *   Follow the interactive setup wizard. Create a new remote (`n`).
    *   Give it a memorable name (e.g., `gdrive`, `onedrive`). This name is the `RCLONE_REMOTE` you will use later in the configuration.
    *   Complete the authentication process for your chosen cloud service.

3.  **Test the Remote**: Verify that your remote is working by listing its root directory.
    *   Run `rclone lsd your_remote_name:` (e.g., `rclone lsd gdrive:`).
    *   You should see a list of folders from your cloud storage.

---

## Step 2: Configure Lightroom Classic

### A. Set up Folders
You need to create a dedicated folder structure on your local machine. This is where photos will be processed.

1.  **Create a Root Folder**: Choose a location for your automation workflow. For example:
    *   macOS/Linux: `/Users/your_user/Pictures/LightroomAutomation`
    *   Windows: `C:\Users\YourUser\Pictures\LightroomAutomation`

2.  **Create Subfolders**: Inside your root folder, create the following subdirectories:
    *   `INBOX`: Temporary holding area for new photos.
    *   `WATCHED`: The folder Lightroom will monitor for auto-import. **This folder must be empty.**
    *   `EXPORT`: Where the final, processed JPEGs will be saved.
    *   `PHOTOS`: The final destination where Lightroom will organize the imported RAW/source files.

### B. Configure Auto Import
1.  In Lightroom Classic, go to `File > Auto Import > Auto Import Settings...`.
2.  **Watched Folder**: Click `Choose...` and select the `WATCHED` folder you created.
3.  **Destination**:
    *   Click `Choose...` and select the `PHOTOS` folder. This is where Lightroom will store the original files after importing them.
    *   You can organize them into subfolders by date, which is a common practice.
4.  **Develop Settings**:
    *   From the `Develop Settings` dropdown, select the preset you want to apply automatically to all imported photos. This is the core of the automatic processing.
    *   Ensure this preset includes all the edits you want (e.g., color correction, lens profiles, etc.).
5.  **Enable Auto Import**: Go to `File > Auto Import > Enable Auto Import`.

### C. Create an Export Preset
The Lua plug-in needs an Export Preset to know how to save the final JPEGs.

1.  Select any photo in Lightroom.
2.  Go to `File > Export...`.
3.  Configure the export settings as desired:
    *   **Export Location**: Set it to `Specific folder` and choose the `EXPORT` folder you created earlier.
    *   **File Naming**: Choose your preferred naming convention.
    *   **File Settings**: Set the format to `JPEG`, quality to 80-100, and color space to `sRGB`.
    *   **Metadata**: Decide what metadata to include.
4.  **Save the Preset**:
    *   On the left side of the Export dialog, click `Add`.
    *   **Preset Name**: Give it a clear name (e.g., `CloudUploadJPEG`). **You will need this exact name for the plug-in settings.**
    *   **Folder**: Choose `User Presets`.
    *   Click `Create`.

### D. Install and Configure the Lua Plug-in
1.  **Copy the Plug-in**:
    *   Copy the entire `LightroomAutoExport.lrplugin` folder from the `lightroom_plugin` directory into the folder where Lightroom stores its plug-ins. A simple way to find this is to go to `File > Plug-in Manager...`, click `Add`, and note the directory that opens.
2.  **Add the Plug-in**:
    *   In the Plug-in Manager, click `Add`, navigate to where you copied the folder, and select `LightroomAutoExport.lrplugin`.
3.  **Configure the Plug-in**:
    *   With "Lightroom Auto Export" selected in the manager, enter the following settings:
        *   **Enable Auto Export**: Make sure this is checked.
        *   **Export Folder Path**: Enter the **full, absolute path** to the `EXPORT` folder you created.
        *   **Export Preset Name**: Enter the **exact name** of the Export Preset you created (e.g., `CloudUploadJPEG`).
    *   Click **Save**.
4.  **Restart Lightroom**: It's a good practice to restart Lightroom Classic for all settings to take effect.

---

## Step 3: Install and Configure the Python Daemon
1.  **Copy Files**: Copy the `python_daemon` directory to a permanent location on your computer (e.g., alongside your `LightroomAutomation` folder).
2.  **Create a Virtual Environment (Recommended)**:
    *   Open a terminal or command prompt in the `python_daemon` directory.
    *   Run: `python3 -m venv venv`
    *   Activate it:
        *   macOS/Linux: `source venv/bin/activate`
        *   Windows: `.\venv\Scripts\activate`
3.  **Install Dependencies**:
    *   Run: `pip install -r requirements.txt`
4.  **Configure the `.env` file**:
    *   In the `python_daemon` directory, copy the `../config_examples/.env.example` file and rename it to `.env`.
    *   Open the `.env` file and fill in all the required values:
        *   `PROJECT_ROOT`: The path to your main `LightroomAutomation` folder.
        *   `SOURCE_DRIVE`: The mount point of your SD card (e.g., `/Volumes/EOS_DIGITAL` on macOS, `E:\` on Windows).
        *   `INBOX_DIR`, `WATCHED_DIR`, `EXPORT_DIR`: The full paths to the folders you created.
        *   `RCLONE_REMOTE`: The name you gave your `rclone` remote.
        *   `RCLONE_DEST_PATH`: The folder on your cloud drive where photos should be uploaded (e.g., `Photography/Uploads`).

---

## Step 4: Set up the Automation Service
This ensures the Python daemon runs automatically in the background. Follow the instructions for your operating system.

### On Linux (systemd + udev)
1.  **Edit the Service File**:
    *   Open `config_examples/lightroom_automation.service`.
    *   Change `User=your_user` to your actual username.
    *   Update the `ExecStart` and `WorkingDirectory` paths to point to your `python_daemon` installation.
2.  **Install the Service**:
    *   `sudo cp config_examples/lightroom_automation.service /etc/systemd/system/`
3.  **Install the udev Rule**:
    *   `sudo cp config_examples/99-lightroom-automation.rules /etc/udev/rules.d/`
4.  **Reload and Enable**:
    *   `sudo systemctl daemon-reload`
    *   `sudo systemctl enable lightroom_automation.service`
    *   `sudo udevadm control --reload-rules && sudo udevadm trigger`

### On macOS (launchd)
1.  **Edit the .plist File**:
    *   Open `config_examples/com.lightroom-automation.daemon.plist`.
    *   Replace **all placeholder paths** with the absolute paths to your Python executable and the `main.py` script.
2.  **Install the Agent**:
    *   Copy the edited file to `~/Library/LaunchAgents/`.
3.  **Load the Agent**:
    *   Open a terminal and run: `launchctl load ~/Library/LaunchAgents/com.lightroom-automation.daemon.plist`
    *   The daemon will now run automatically on login.

### On Windows (Task Scheduler)
-   Follow the detailed instructions in the `config_examples/windows_task_scheduler_setup.md` file.

---

## Usage
Once everything is set up:
1.  **Insert an SD card or connect your camera.**
2.  The Python daemon will detect the device and find the `DCIM` folder.
3.  It will copy new photos into your `INBOX` folder and immediately move them to the `WATCHED` folder.
4.  Lightroom's Auto Import will pick up the files, apply your chosen Develop Preset, and move the originals to your `PHOTOS` library folder.
5.  The Lua plug-in will detect the newly imported photos and run your Export Preset, saving JPEGs into the `EXPORT` folder.
6.  The Python daemon will detect new files in the `EXPORT` folder and use `rclone` to sync them to your cloud storage.

You can monitor the process by checking the log file specified in your `.env` configuration.