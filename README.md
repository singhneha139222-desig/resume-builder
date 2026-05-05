# Pressroom Resume Builder 🚀

A modern, full-stack Resume Builder application designed to help users create professional, ATS-friendly resumes effortlessly. The application features a dynamic React-based frontend for a seamless user experience and a robust FastAPI Python backend for data management and high-quality PDF generation.

## 🌟 Features
- **Interactive UI:** Real-time resume preview as you type, built with React and Tailwind CSS.
- **Multiple Templates:** Choose from different professional templates (e.g., Classic, Architect, Editorial).
- **PDF Export:** High-quality PDF generation using MS Edge Headless / WeasyPrint and Jinja2 templates.
- **Form Validation:** Robust client-side validation using React Hook Form.
- **Data Persistence:** Securely save and manage resume data using MongoDB.
- **Responsive Design:** Works smoothly on desktops, tablets, and mobile devices.

## 🛠️ Tech Stack

### Frontend (`/frontend`)
- **Framework:** React 19
- **Styling:** Tailwind CSS, Radix UI Primitives, clsx, tailwind-merge
- **Routing:** React Router v7
- **Forms & State:** React Hook Form, @hookform/resolvers
- **HTTP Client:** Axios
- **Build Tool:** CRACO (Create React App Configuration Override)

### Backend (`/backend`)
- **Framework:** FastAPI (Python 3)
- **Database:** MongoDB (Motor async driver)
- **PDF Generation:** MS Edge Headless (Windows fallback) / WeasyPrint, Jinja2
- **Server:** Uvicorn

## 📂 Project Structure

```text
📦 pressroom-resume-builder
 ┣ 📂 frontend        # React.js frontend application
 ┣ 📂 backend         # FastAPI Python backend
 ┣ 📜 .gitignore      # Git ignore rules
 ┣ 📜 vercel.json     # Unified Vercel configuration for deployment
 ┗ 📜 README.md       # Project documentation
```

## 📋 Prerequisites
Ensure you have the following installed on your local machine:
- **Node.js** (v16 or higher) & **npm** / **yarn**
- **Python 3.9+** 
- **MongoDB** (Running locally or via MongoDB Atlas)

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone <your-repository-url>
cd pressroom-resume-builder
```

### 2. Backend Setup (FastAPI)
1. Navigate to the Python backend directory:
   ```bash
   cd backend
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Update your `.env` with your MongoDB connection string (`MONGO_URL` and `DB_NAME`).
4. Build and run the application:
   ```bash
   python server.py
   ```
   The backend API will start running on `http://localhost:8000`.

### 3. Frontend Setup (React)
1. Open a new terminal instance and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install all dependencies:
   ```bash
   npm install
   ```
3. Start the React development server:
   ```bash
   npm start
   ```
   The frontend will start running on `http://localhost:3000`.

## ☁️ Deployment (Vercel)

Both the frontend and backend are pre-configured to be deployed on **Vercel**. 
- You can deploy the entire repository as a single Vercel project using the root `vercel.json` file. This handles routing frontend requests to the React build, and `/api/*` requests to the Python backend seamlessly.
- Additionally, a `vercel.json` has been included in the `backend` folder if you prefer to deploy them as separate projects.

**Note on PDF Generation on Vercel:** Vercel serverless functions do not include full browser binaries. The backend is configured to fall back to `WeasyPrint` when running on Linux/Mac/Vercel.

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! 
Feel free to check the issues page if you want to contribute.

## 📝 License
This project is open-source and available under the [MIT License](LICENSE).
