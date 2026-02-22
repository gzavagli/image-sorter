# Product Requirements Document: Image Sorter

## 1. Overview
The Image Sorter is an application designed for photographers to efficiently sort a folder of photos (in NEFF or JPEG format) from best to worst. The core mechanic is a series of A/B comparisons where the user chooses the best photo between two options. Once the user confirms the sorting process is complete, the application will copy the files into a new `ranked` subfolder and prepend a numerical prefix (e.g., `1_`, `2_`) so that the photos naturally sort from best to worst. Original files are preserved untouched.

## 2. Target Audience
Photographers who need a fast, intuitive way to cull and rank a batch of photos, especially large RAW files or high-resolution JPEGs. Shooters who use "RAW+JPEG" sidecar pairs will have both file types automatically grouped and ranked together.

## 3. Key Features
- **Local Folder Selection:** Ability to load a local folder containing `.neff` and `.jpeg`/`.jpg` files.
- **Sidecar Pairing:** The backend automatically groups RAW files and their matching JPEG counterparts as a single distinct photo so they don't get compared against each other, and copy together during completion.
- **A/B Comparison Interface:** A web-based UI that presents two distinct images side-by-side. The user clicks on the better image to establish a ranking.
- **Sorting Algorithm:** An algorithm (e.g., probability-based Elo) to rank the images efficiently based on random comparison pairs.
- **Progress Tracking & Completion:** A flow to indicate how many comparisons are left or to manually confirm when the ranked list is "good enough" via a custom confirmation modal.
- **Automated Copy to Ranked Subfolder:** Generates a new subfolder (`ranked`, `ranked1`, etc.) and neatly copies all processed files preserving EXIF data and applying a numeric prefix for ordered viewing.

## 4. Non-Functional Requirements
- **Web-Based Interface:** The UI must run in a web browser for cross-platform modern accessibility without visual bugs or sticky hover states.
- **Local Execution:** The app must run locally with access to process local files (large NEFF formats) safely without overwriting originals.
- **Performance & Resiliency:** Fast loading of images. The backend extracts previews synchronously using a thread pool to prevent starvation, and the frontend automatically retries image loading if network blips occur.

## 5. User Flow
1. **Launch:** User starts the local backed server and opens the web interface.
2. **Select Folder:** User inputs or selects the absolute path to a folder containing the photos.
3. **Compare:** The UI presents two images. The user clicks the preferred one, and the frontend asynchronously loads the next pair with retry resiliency.
4. **Finish:** The user clicks "Finish & Copy" and confirms via a popup modal.
5. **Copy:** The application copies all processed files into a new `ranked` subfolder in the source directory, prepending a numeric rank identifier to each pair.
6. **Done:** The UI shows a success message with the final subfolder name.
