# How to Run Saamna AI on Google Colab (Secure Edition)

This guide helps you run the Saamna AI Face Matcher on Google Colab with **Free GPU Acceleration**.

**Prerequisites:**
1.  **Google API Key**: For accessing Drive folders.
    *   Go to [Google Cloud Console](https://console.cloud.google.com/).
    *   Create a **New Project**.
    *   Go to **APIs & Services** > **Library**.
    *   Search for **"Google Drive API"** and click **Enable**.
    *   Go to **APIs & Services** > **Credentials**.
    *   Click **Create Credentials** > **API Key**.
    *   Copy this key.
2.  **Ngrok Auth Token**: For the public link (Free at [dashboard.ngrok.com](https://dashboard.ngrok.com/signup)).

## Step 1: Upload to Google Drive
1.  Go to your **Google Drive** (drive.google.com).
2.  Create a folder named **`Saamna`**.
3.  Upload **only these files** from the project:
    *   `web_app.py`
    *   `requirements.txt`
    *   `Saamna_Colab.ipynb`
    *   `templates` folder
    *   *(Do NOT upload `.env` or your virtual environment)*

## Step 2: Open the Notebook
1.  Open `Saamna_Colab.ipynb` in Colab.
2.  **Important**: Set Runtime to **T4 GPU** (`Runtime` > `Change runtime type`).

## Step 3: Run & Authenticate
1.  Run the cells in order.
2.  **Security Check**: The notebook will pause and ask for your keys.
    *   **Paste your Google API Key** (Input is hidden for security).
    *   **Paste your Ngrok Token** (Input is hidden).
3.  Press Enter after each paste.

## Step 4: Launch
1.  Wait for the dependencies to install.
2.  Look for the **Big Fire Emjoii** 🔥 in the output.
3.  Click the `https://....ngrok-free.app` link.

**Enjoy fast face matching!**
