# Technical Design Document: Image Sorter

## 1. Architecture Overview
The application will use a local client-server architecture. This is required because a regular web site cannot directly access and rename files on the user's local file system or efficiently parse NEFF (Nikon RAW) files for preview rendering.

- **Backend:** 
  - Handles reading the local directory.
  - Generates fast, web-friendly preview images (JPEGs) from NEFF and high-res JPEG files.
  - Manages the state of the sorting algorithm.
  - Renames the files on the local file system once the sorting is complete.
- **Frontend (Web-based):** 
  - A modern web application (HTML/CSS/JS) served by the backend.
  - Provides the A/B comparison UI.
  - Communicates with the backend via REST APIs.

## 2. Technology Stack
- **Backend:** Python (with FastAPI/Flask or local built-in server). Python is strictly preferred due to its rich ecosystem for handling images and RAW files (e.g., `rawpy`, `Pillow`, or automated shell calls to `exiftool`) in an efficient manner.
- **Frontend:** Vanilla HTML/CSS/JS or a lightweight build framework (e.g., Vite). Given the emphasis on styling, the UI should use modern Vanilla CSS or TailwindCSS to ensure a premium aesthetic (dark mode, glassmorphism, micro-animations).
- **Image Processing:** `rawpy` or `exiftool` to extract the embedded JPEG preview from NEFF files for instant frontend display. Reading full raw sensor data is unnecessary and too slow.

## 3. Core Components
### 3.1 Image Extraction & Serving
- **JPEG Files:** Can be served directly or resized for faster loading using `Pillow`.
- **NEFF Files:** The backend MUST extract the embedded preview. Parsing the full RAW data is too slow. `exiftool` or `rawpy` should be used to extract the thumbnail/preview JPEG on the fly or pre-cached in memory/disk upon folder selection.

### 3.2 Sorting Algorithm
- **Merge Sort / Tournament Sort:** To get a deterministic ranked list, a merge sort or binary insertion sort approach where the comparison function is manual (user input) is ideal. 
- **Elo System / Random Pairs (Alternative):** If the dataset is large, true merge sort requires $O(N \log N)$ manual comparisons, which is tedious. An Elo rating system or an approximation algorithm might be implemented where the user just keeps comparing random or closely ranked pairs until they click "Done".
- *Implementation:* The backend will hold the state of the sort. It will expose an endpoint `/api/next-pair` and `/api/vote`.

### 3.3 File System Operations
- The backend will scan the provided directory path.
- Upon completion, the backend will iterate through the finally sorted list and use standard file system APIs (`os.rename` or `shutil.move`) to prepend the rank (e.g., `0001_`, `0002_`) to the filename.

## 4. API Endpoints
- `GET /api/images?path={folder_path}`: Scans directory, extracts previews, initializes sort.
- `GET /api/next-pair`: Returns the URLs/IDs of the next two images to compare.
- `POST /api/vote`: Payload `{ winner_id, loser_id }`. Advances the sorting algorithm state.
- `POST /api/complete`: Finalizes the sort and triggers the renaming of the files on disk. Returns a success status.
- `GET /preview/{image_id}`: Serves the extracted JPEG preview of the given image.
