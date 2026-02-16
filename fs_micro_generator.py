import streamlit as st
import zipfile
import io
import os
from pathlib import Path

# Templates for different components
TEMPLATES = {
    "frontend": {
        "react": {
            "package.json": """{
  "name": "frontend",
  "version": "0.1.0",
  "private": true,
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1",
    "web-vitals": "^2.1.4"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "eslintConfig": {
    "extends": [
      "react-app",
      "react-app/jest"
    ]
  },
  "browserslist": {
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  }
}""",
            "src/App.js": """import logo from './logo.svg';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <img src={logo} className="App-logo" alt="logo" />
        <p>
          Edit <code>src/App.js</code> and save to reload.
        </p>
        <a
          className="App-link"
          href="https://reactjs.org"
          target="_blank"
          rel="noopener noreferrer"
        >
          Learn React
        </a>
      </header>
    </div>
  );
}

export default App;""",
            "src/index.js": """import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);""",
            "public/index.html": """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <link rel="icon" href="%PUBLIC_URL%/favicon.ico" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="#000000" />
    <meta
      name="description"
      content="Web site created using create-react-app"
    />
    <link rel="apple-touch-icon" href="%PUBLIC_URL%/logo192.png" />
    <link rel="manifest" href="%PUBLIC_URL%/manifest.json" />
    <title>React App</title>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
  </body>
</html>"""
        }
    },
    "backend": {
        "nodejs": {
            "package.json": """{
  "name": "backend",
  "version": "1.0.0",
  "description": "Backend API server",
  "main": "server.js",
  "scripts": {
    "start": "node server.js",
    "dev": "nodemon server.js"
  },
  "dependencies": {
    "express": "^4.18.2",
    "cors": "^2.8.5",
    "dotenv": "^16.0.3"
  },
  "devDependencies": {
    "nodemon": "^2.0.20"
  }
}""",
            "server.js": """const express = require('express');
const cors = require('cors');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json());

// Routes
app.get('/api/health', (req, res) => {
  res.json({ status: 'OK', message: 'Backend is running' });
});

// Start server
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});""",
            ".env": """PORT=5000
NODE_ENV=development"""
        }
    },
    "database": {
        "mongodb": {
            "docker-compose.yml": """version: '3.8'
services:
  mongodb:
    image: mongo:latest
    container_name: mongodb
    restart: always
    ports:
      - "27017:27017"
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: password
    volumes:
      - mongodb_data:/data/db

volumes:
  mongodb_data:"""
        }
    },
    "deployment": {
        "docker": {
            "Dockerfile": """FROM node:16-alpine

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "start"]""",
            "docker-compose.yml": """version: '3.8'
services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

  backend:
    build: ./backend
    ports:
      - "5000:5000"
    depends_on:
      - mongodb
    environment:
      - MONGO_URI=mongodb://mongodb:27017/myapp

  mongodb:
    image: mongo:latest
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db

volumes:
  mongodb_data:"""
        }
    }
}

def generate_code(frontend, backend, database, deployment):
    """Generate code based on selected tech stack"""
    generated_files = {}

    # Generate frontend
    if frontend in TEMPLATES["frontend"]:
        for file_path, content in TEMPLATES["frontend"][frontend].items():
            generated_files[f"frontend/{file_path}"] = content

    # Generate backend
    if backend in TEMPLATES["backend"]:
        for file_path, content in TEMPLATES["backend"][backend].items():
            generated_files[f"backend/{file_path}"] = content

    # Generate database
    if database in TEMPLATES["database"]:
        for file_path, content in TEMPLATES["database"][database].items():
            generated_files[f"database/{file_path}"] = content

    # Generate deployment
    if deployment in TEMPLATES["deployment"]:
        for file_path, content in TEMPLATES["deployment"][deployment].items():
            generated_files[f"{file_path}"] = content

    return generated_files

def create_zip(files_dict):
    """Create a ZIP file from the generated files"""
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for file_path, content in files_dict.items():
            zip_file.writestr(file_path, content)
    zip_buffer.seek(0)
    return zip_buffer

def main():
    st.set_page_config(
        page_title="FSMICROGENERATOR",
        page_icon="🚀",
        layout="wide"
    )

    st.title("🚀 FSMICROGENERATOR")
    st.markdown("**Microservices Driven Automation in Full Stack Development**")
    st.markdown("Bridging Efficiency and Innovation with FSMICROGENERATOR using Streamlit")

    st.markdown("---")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("⚙️ Tech Stack Configuration")

        # Frontend selection
        frontend_options = list(TEMPLATES["frontend"].keys())
        frontend = st.selectbox(
            "Frontend Framework",
            frontend_options,
            index=0 if frontend_options else None
        )

        # Backend selection
        backend_options = list(TEMPLATES["backend"].keys())
        backend = st.selectbox(
            "Backend Framework",
            backend_options,
            index=0 if backend_options else None
        )

        # Database selection
        database_options = list(TEMPLATES["database"].keys())
        database = st.selectbox(
            "Database",
            database_options,
            index=0 if database_options else None
        )

        # Deployment selection
        deployment_options = list(TEMPLATES["deployment"].keys())
        deployment = st.selectbox(
            "Deployment",
            deployment_options,
            index=0 if deployment_options else None
        )

        if st.button("🚀 Generate Full Stack Code", type="primary"):
            with st.spinner("Generating your full stack application..."):
                generated_files = generate_code(frontend, backend, database, deployment)

                if generated_files:
                    st.session_state.generated_files = generated_files
                    st.session_state.generation_complete = True
                    st.success("✅ Code generation complete!")
                else:
                    st.error("❌ No files generated. Please check your selections.")

    with col2:
        if 'generation_complete' in st.session_state and st.session_state.generation_complete:
            st.subheader("📁 Generated Files")

            # Display file structure
            st.markdown("**Project Structure:**")
            file_tree = ""
            for file_path in sorted(st.session_state.generated_files.keys()):
                file_tree += f"📄 {file_path}\n"
            st.code(file_tree, language="text")

            # Download button
            zip_buffer = create_zip(st.session_state.generated_files)
            st.download_button(
                label="📥 Download Generated Code (ZIP)",
                data=zip_buffer,
                file_name="fullstack_app.zip",
                mime="application/zip",
                type="primary"
            )

            # Preview some files
            st.subheader("👀 File Preview")
            selected_file = st.selectbox(
                "Select a file to preview:",
                list(st.session_state.generated_files.keys())
            )

            if selected_file:
                st.code(st.session_state.generated_files[selected_file], language="javascript")

    st.markdown("---")
    st.markdown("### 📚 About FSMICROGENERATOR")
    st.markdown("""
    FSMICROGENERATOR is an innovative tool that automates the creation of full-stack applications
    by generating boilerplate code for microservices architecture. It bridges the gap between
    development efficiency and technological innovation by providing:

    - **Rapid Prototyping**: Generate complete project structures in seconds
    - **Best Practices**: Pre-configured templates with industry standards
    - **Microservices Ready**: Modular architecture for scalable applications
    - **Technology Agnostic**: Support for multiple frameworks and databases
    """)

if __name__ == "__main__":
    main()
