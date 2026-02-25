# AuraCore: Academic Burnout Detection App

A futuristic, Google Antigravity-style Interactive AI Web Application for predicting student burnout. This project combines a machine-learning pipeline extracted from a Jupyter Notebook with a futuristic 3D React frontend and a robust Flask backend.

## Project Structure

- `backend/`: Flask API that serves the trained `model.pkl`.
- `frontend/`: React app built with Vite, Tailwind CSS, Framer Motion, GSAP, and Three.js.
- `export_model_guide.py`: A guide script on how to export your Jupyter Notebook model into a pipeline.

---

## Step 1: Export Your Notebook Model

**DO NOT retrain your model in the Flask application.** The backend is designed for production inference only.
Read `export_model_guide.py` to see how to pack your preprocessing (`ColumnTransformer`) and your trained algorithm (e.g., `RandomForestClassifier`) into a single `Pipeline`. 

1. Export the model inside your Jupyter Notebook using `joblib.dump(pipeline, 'model.pkl')`.
2. Move the generated `model.pkl` to the `backend/` directory of this project.

---

## Step 2: Running Locally

### Backend
1. Open a terminal and navigate to `backend/`.
2. (Optional) Create a virtual environment: `python -m venv venv` and activate it.
3. Install requirements: `pip install -r requirements.txt`.
4. Ensure `model.pkl` is inside the `backend/` folder.
5. Run the API: `python app.py`. (Runs on `http://127.0.0.1:5000`)

### Frontend
1. Open a second terminal and navigate to `frontend/`.
2. Install dependencies: `npm install`.
3. Start the dev server: `npm run dev`.
4. Open your browser to the local Vite URL (e.g. `http://localhost:5173`).

---

## Step 3: Deployment Guide

### Deploying the Backend on Render
1. Push this code to a GitHub repository.
2. Go to [Render](https://render.com) and create a **New Web Service**.
3. Connect your GitHub repository.
4. Settings:
   - **Root Directory**: `backend` (or leave empty and adjust build command)
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app` (Make sure to add `gunicorn` to your `requirements.txt` if using Linux, or use `waitress-serve --port=$PORT app:app`)
5. Deploy. Once successful, copy the backend URL (e.g., `https://auracore-api.onrender.com`).

### Deploying the Frontend on Vercel
1. Go to [Vercel](https://vercel.com) and Add New Project.
2. Select your GitHub repository.
3. In the framework settings, select **Vite**.
4. Set the **Root Directory** to `frontend`.
5. **Environment Variables**:
   Currently, the React app hardcodes `http://localhost:5000/predict` in `src/App.jsx`. Before pushing:
   - Modify `src/App.jsx` to use an environment variable for the backend URL (e.g., `import.meta.env.VITE_API_URL`).
   - Add `VITE_API_URL` to Vercel's Environment Variables with your Render backend URL.
6. Click Deploy.

## Troubleshooting
- **CORS Error**: Ensure the Flask backend has `flask-cors` installed and is allowing requests from your Vercel URL.
- **Missing Features / 400 Error**: The frontend expects 6 features (`study_hours`, `sleep_hours`, `stress_level`, `exam_pressure`, `motivation_level`, `social_support`). Ensure your `model.pkl` Pipeline was trained on these exact columns in this specific order.
