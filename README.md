# Saamna AI 👁️

**High-Accuracy Face Matching System for Google Drive**

Saamna AI is a powerful web application that matches a source face against thousands of images stored in a Google Drive folder. It uses state-of-the-art Deep Learning models (`ArcFace` + `RetinaFace`) to provide forensic-level accuracy.

![Saamna AI Demo](https://via.placeholder.com/800x400?text=Saamna+AI+Dashboard)

## 🚀 Features
*   **True In-Memory Processing**: Images are streamed directly from Google Drive to RAM. Zero disk usage ensures privacy and speed.
*   **State-of-the-Art Accuracy**: Powered by **ArcFace** (Model) and **RetinaFace** (Detector).
*   **Rate Limit Bypass**: Smart "Thumbnail Trick" to scan thousands of images without hitting Google API quotas.
*   **Live Results**: Real-time progress updates and match notifications via Server-Sent Events (SSE).
*   **Dual Options**: Run it on **Local CPU** or **Google Colab** (Free T4 GPU).

## 🛠️ Tech Stack
*   **Core**: Python, Flask, DeepFace
*   **AI Models**: ArcFace, RetinaFace, TensorFlow
*   **Integration**: Google Drive API v3
*   **Frontend**: HTML5, Tailwind-style CSS, JS (SSE)

## ☁️ Running the App

### Option 1: Google Colab (Recommended for Speed)
Get roughly **10x performance** by using Google's free T4 GPUs.
*   See **[COLAB_GUIDE.md](COLAB_GUIDE.md)** for detailed setup instructions.

### Option 2: Local CPU (Windows/Mac/Linux)
1.  **Clone the Repo**:
    ```bash
    git clone https://github.com/yourusername/saamna-ai.git
    cd saamna-ai
    ```

2.  **Install Dependencies**:
    ```bash
    python -m venv venv
    # Windows:
    .\venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate
    
    pip install -r requirements.txt
    ```

3.  **Configure API Key**:
    *   Create a `.env` file in the root.
    *   Add: `GOOGLE_API_KEY=your_key_here`

4.  **Run**:
    ```bash
    python web_app.py
    ```
    *   Visit `http://127.0.0.1:5000`

## 📜 License
**Non-Commercial License**. See [LICENSE](LICENSE) file.
Strictly prohibited for commercial use without permission.

---
*Created by Sayed Zahur (Mohd Jahur Zaidi).*
