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
- **NEFF Files:** The backend MUST extract the embedded preview from NEFF files. `rawpy` extraction requires significant processing and disk I/O, so FastAPI will execute the preview fetching synchronously within a background thread pool (`def` instead of `async def`) to avoid event loop starvation and dropped frontend connections.
- **Sidecar Pairing:** Photography often produces side-by-side matches (e.g., `DSC01.NEF` and `DSC01.JPG`). To prevent visually identical images from being paired against each other in the UI, the backend will group loaded files by their exact base name sans extension. The UI will retrieve a single paired instance, prioritizing the fastest preview medium (`.jpg` over `.nef`), and sorting outcomes will apply identically to both connected files.

### 3.2 Sorting Algorithm
- **Merge Sort / Tournament Sort:** To get a deterministic ranked list, a merge sort or binary insertion sort approach where the comparison function is manual (user input) is ideal. 
- **Elo System / Random Pairs (Alternative):** If the dataset is large, true merge sort requires $O(N \log N)$ manual comparisons, which is tedious. An Elo rating system or an approximation algorithm might be implemented where the user just keeps comparing random or closely ranked pairs until they click "Done".
- *Implementation:* The backend will hold the state of the sort. It will expose an endpoint `/api/next-pair` and `/api/vote`.

### 3.3 File System Operations
- The backend will scan the provided directory path.
- Upon completion, the backend will iterate through the finally sorted state dictionary.
- Standard file system APIs (`os.makedirs` and `shutil.copy2`) will be used to generate a sequentially unique `ranked` subfolder and copy the paired files inside, automatically prepending the rank (e.g., `01_DSC01.NEF`). Original files remain entirely untouched in the root path.

## 4. API Endpoints
- `GET /api/images?path={folder_path}`: Scans directory, extracts previews, constructs base-name pairs, initializes sort.
- `GET /api/next-pair`: Returns the URLs/IDs of the next two distinct images/pairs to compare.
- `POST /api/vote`: Payload `{ winner_id, loser_id }`. Advances the sorting algorithm state.
- `POST /api/complete`: Finalizes the sort and triggers the copying of the identical files/pairs to a ranked subfolder. Returns a success status message containing the destination directory name.
- `GET /preview/{image_id}`: Serves the extracted JPEG preview of the respective original or sidecar image synchronously.

## 5. Testing Strategy

### 5.1 End-to-End (E2E) Test Flow
The application heavily relies on visual interaction and file system manipulation. Traditional unit tests for the frontend would be brittle compared to an automated or manual E2E test verifying the core user journey.

**Test Environment:**
- A dedicated test folder containing a known set of 10 dummy images (e.g., `test_images`).

### 5.2 Specific Test Cases

#### TC1: Directory Loading
- **Action:** Enter the absolute path to `test_images` and click "Load Directory".
- **Expected Result:** The application successfully parses the directory, transitions to the comparison view, and does not display the "Directory not found" error. The header indicates the correct number of images loaded (`Images: 10`).

#### TC2: Image Comparison & Voting
- **Action:** In the Compare View, hover over the left and right images (verifying the glassmorphic overlay appears correctly). Click to vote for an image at least 5 times.
- **Expected Result:** Both images must render successfully on the screen without any broken link icons (verifying the retry wrapper and backend concurrency). The images transition upon clicking. The 'Comparisons' counter increments with each click. The hover state immediately resets to prevent "sticky" UI bugs.

#### TC3: Completion and File Copying
- **Action:** After multiple cast votes, click the "Finish & Copy" button in the header.
- **Expected Result:** A custom HTML confirmation modal should appear asking to finish and copy sorted files.
- **Action:** Click "Yes, Copy Files" in the modal.
- **Expected Result:** The success view appears with the message "Sorting Complete!". The message confirms files were copied to a `ranked` folder.
- **Action (File System):** Verify that the original 10 images in `test_images` are entirely untouched. Verify a new subfolder `ranked` (or `ranked{N}`) has been created containing the 10 images, prefixed with numbers (`1_name.jpg`, `2_name.jpg`, etc.).

### 5.3 Test Environment Teardown
- **Action:** At the end of a test session, delete any generated `ranked` (or `ranked{N}`) folders to ensure a clean state for subsequent test runs. The `test_images` root folder and the original 10 dummy images should be preserved to remain available for future testing.

