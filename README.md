# Image Sorter Pro

A lightning-fast, web-based tool designed for photographers to effortlessly cull and rank folders of photos (specifically high-resolution JPEGs and `.neff` RAW files).

Instead of endlessly scrolling through a grid, Image Sorter Pro pits your photos against each other in an intuitive side-by-side **A/B comparison** tournament. Once you're finished, it automatically copies and sequentially numbers your rankings into a organized subfolder—leaving your original files completely untouched.

## ✨ Features

- **Blazing Fast Previews:** Built on FastAPI, the backend synchronously extracts embedded JPEGs from hefty `.neff` RAW files using `rawpy` for instant browser rendering without lag.
- **Sidecar Pairing:** Shoot in RAW + JPEG? The sorter intelligently groups matched sidecar files (e.g., `DSC01.NEF` and `DSC01.JPG`) during the voting phase so you never compare identical images, and copies them *both* together to the final ranked directory.
- **Dynamic Elo Voting:** Uses a specialized sorting algorithm to naturally bubble up your best shots through rapid-fire A/B clicks.
- **Premium Glassmorphic UI:** A beautifully designed Vanilla CSS dark-mode interface with smooth micro-animations.
- **Non-Destructive File Copying:** Upon completion, your original directory remains pristine. All sorted images are safely copied into a new `ranked` subfolder and prefixed (e.g., `01_DSC01.NEF`, `02_...`).

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- A modern web browser (Chrome, Firefox, Safari)

### Installation

1. Clone or download this repository.
2. Initialize a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
3. Install the required dependencies:
   ```bash
   pip install fastapi uvicorn rawpy Pillow pydantic
   ```

### Running the App

1. Start the local FastAPI server:
   ```bash
   uvicorn main:app --port 8000
   ```
2. Open your web browser and navigate to:
   [http://localhost:8000](http://localhost:8000)

## 📸 How to Use

1. **Load a Directory:** Enter the absolute system path to your folder of images (e.g., `/Users/username/Pictures/Shoot_01`) and press **Load Directory**.
2. **Start Voting:** Two images will appear side-by-side. Simply click on the image you prefer. The sorter will instantly serve up the next pair.
3. **Finish & Copy:** Once you feel confident the algorithm has collected enough data (keep an eye on the "Comparisons" counter), click the **Finish & Copy** button in the top right header.
4. **Done:** Check your source directory in Finder. You will see a new `ranked` folder containing your perfectly sorted files!

## 📚 Documentation

For an in-depth look at the project's features and architecture, please refer to the following documents:
- [Product Requirements Document (PRD)](PRD.md): Overview of features, target audience, and user flows.
- [Technical Design Document (TDD)](TDD.md): Architectural details, sorting algorithms, and API specifications.

---
*Built as a performant, local-first solution for rapid photography workflow culling.*
