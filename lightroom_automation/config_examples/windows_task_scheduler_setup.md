# Setting up the Python Daemon on Windows with Task Scheduler

On Windows, the most reliable way to run a script at login is by using the Task Scheduler. This guide will walk you through creating a task that starts the Lightroom Automation daemon whenever you log in to your computer.

### Prerequisites

1.  **Python Installed**: Ensure you have Python installed on your system and know the path to the `python.exe` executable. If you are using a virtual environment (recommended), you will need the path to the `python.exe` inside the venv's `Scripts` folder.
2.  **Dependencies Installed**: Make sure you have installed the required Python packages by running `pip install -r requirements.txt` in the `python_daemon` directory.
3.  **Configuration Ready**: You must have a `.env` file inside the `python_daemon` directory with your specific paths configured. You can copy and rename the `.env.example` file from the `config_examples` folder.

---

### Step-by-Step Instructions

1.  **Open Task Scheduler**:
    *   Press the `Windows Key`, type "Task Scheduler," and press Enter.

2.  **Create a New Task**:
    *   In the right-hand "Actions" pane, click on **Create Basic Task...**.

3.  **Name the Task**:
    *   **Name**: `Lightroom Automation Daemon`
    *   **Description**: `Starts the Python script to automate Lightroom imports and uploads.`
    *   Click **Next**.

4.  **Set the Trigger**:
    *   Choose **When I log on**. This will start the task automatically every time you log in to your user account.
    *   Click **Next**.

5.  **Define the Action**:
    *   Select **Start a program**.
    *   Click **Next**.

6.  **Configure the Program/Script**:
    *   **Program/script**: Enter the **full, absolute path** to your Python executable.
        *   *Example (System Python)*: `C:\Users\YourUser\AppData\Local\Programs\Python\Python39\python.exe`
        *   *Example (Virtual Env)*: `C:\Users\YourUser\Documents\lightroom_automation\venv\Scripts\python.exe`
    *   **Add arguments (optional)**: Enter the **full, absolute path** to the `main.py` script.
        *   *Example*: `C:\Users\YourUser\Documents\lightroom_automation\python_daemon\main.py`
    *   **Start in (optional)**: This is **very important**. Enter the **full, absolute path** to the directory where the `main.py` script is located. This ensures that the script can find the `.env` file.
        *   *Example*: `C:\Users\YourUser\Documents\lightroom_automation\python_daemon\`
    *   Click **Next**.

7.  **Finalize the Task**:
    *   Review your settings on the summary screen.
    *   Check the box that says **Open the Properties dialog for this task when I click Finish**.
    *   Click **Finish**.

8.  **Advanced Properties (Important!)**:
    *   In the Properties window that opens, go to the **Conditions** tab.
    *   Under the "Network" section, uncheck the box that says **Start only if the following network connection is available**. This is crucial because your script manages its own network awareness (via `rclone`) and should be allowed to run even if the network isn't immediately available at login.
    *   Click **OK**.

---

### How to Verify It's Working

1.  **Log Out and Log Back In**: This will trigger the task to run.
2.  **Check Task Manager**:
    *   Open Task Manager (`Ctrl+Shift+Esc`).
    *   Go to the "Details" tab.
    *   Look for a `python.exe` or `pythonw.exe` process. The command line should match what you configured.
3.  **Check the Log File**:
    *   Navigate to the log file specified in your `.env` configuration (e.g., `C:\Users\YourUser\Pictures\LightroomAutomation\daemon.log`).
    *   You should see log entries indicating that the daemon has started.

To stop the service, you can either find the task in the Task Scheduler library and click "End," or find the `python.exe` process in Task Manager and end it.