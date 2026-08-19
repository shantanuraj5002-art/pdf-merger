# PDF Merger Web App

A Flask-based web application to merge multiple PDF files with a modern, animated interface using React and Framer Motion.

## Features

- 📤 Drag and drop or click to upload multiple PDFs
- 🔄 Merge PDFs in the order they're uploaded
- ✨ Smooth animations with Framer Motion
- 📱 Responsive design
- 💾 Automatic download of merged PDF

## Installation

1. Make sure you have Python installed
2. Install the required dependencies:
   ```bash
   pip install Flask PyPDF2
   ```

## Running the App

1. Navigate to the pdf-merger directory
2. Run the Flask app:
   ```bash
   python app.py
   ```
3. Open your browser and go to: `http://localhost:5000`

## Usage

1. Click the upload area or drag and drop PDF files
2. Add at least 2 PDF files
3. Click "Merge PDFs" button
4. Your merged PDF will automatically download

## Tech Stack

- **Backend**: Flask, PyPDF2
- **Frontend**: React, Framer Motion
- **Styling**: Custom CSS with gradient backgrounds
