# Product Requirements Document: Image Sorter

## 1. Overview
The Image Sorter is an application designed for photographers to efficiently sort a folder of photos (in NEFF or JPEG format) from best to worst. The core mechanic is a series of A/B comparisons where the user chooses the best photo between two options. Once the user confirms the sorting process is complete, the application will rename the files by adding a prefix (e.g., `001_`, `002_`) so that the photos naturally sort from best to worst in the macOS Finder. 

## 2. Target Audience
Photographers who need a fast, intuitive way to cull and rank a batch of photos, especially large RAW files or high-resolution JPEGs.

## 3. Key Features
- **Local Folder Selection:** Ability to load a local folder containing `.neff` and `.jpeg`/`.jpg` files.
- **A/B Comparison Interface:** A web-based UI that presents two images side-by-side. The user clicks on the better image to establish a ranking.
- **Sorting Algorithm:** An efficient algorithm (e.g., Elo rating system, Merge sort or similar tournament-style sorting) to rank the images with an optimal number of comparisons.
- **Progress Tracking & Completion:** A flow to indicate how many comparisons are left or to manually confirm when the ranked list is "good enough" and complete.
- **Automated File Renaming:** Rename the original files on the local filesystem by prepending a sort index, ensuring they are sorted in Finder.

## 4. Non-Functional Requirements
- **Web-Based Interface:** The UI must run in a web browser for cross-platform modern accessibility.
- **Local Execution:** The app must run locally since it needs to process local files (potentially large raw NEFF files) and perform file system rename operations.
- **Performance:** Fast loading of images. Specifically, the backend must efficiently extract previews from NEFF files to ensure a smooth A/B comparison experience without lag.

## 5. User Flow
1. **Launch:** User starts the local backend server and opens the web interface.
2. **Select Folder:** User inputs or selects the absolute path to a folder containing the photos.
3. **Compare:** The UI presents two images. The user clicks the preferred one. This repeats.
4. **Finish:** The user clicks a "Complete Sorting" button (or the algorithm naturally concludes).
5. **Rename:** The application renames all processed files in the source folder by prepending a numeric rank.
6. **Done:** The UI shows a success message.
