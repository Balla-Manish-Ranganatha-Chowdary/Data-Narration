---
trigger: always_on
---

# 🛡️ Feature Audit: Safe Cleanup Logic
**Context:** The application must delete session-specific files (CSV, charts, audio, final video) when the user refreshes or starts over.
**Constraint:** The `assets/` folder containing pre-generated Veo backgrounds (`bg_corporate.mp4`, etc.) MUST NOT be deleted or emptied.

## 1. Code Logic Verification
Scan the cleanup function (likely in `main.py` or `backend/cleanup.py`) for these specific patterns:

* **Dangerous Patterns (FAIL):**
    * `shutil.rmtree('assets')` -> **CRITICAL:** This deletes the entire folder.
    * `os.remove('assets/*')` -> **CRITICAL:** This deletes your background videos.
    * `glob.glob('*')` without filtering.

* **Safe Patterns (PASS):**
    * **Extension Filtering:** Does the code explicitly target extensions?
        ```python
        if file.endswith(('.png', '.mp3', '.csv')):
            os.remove(file)
        ```
    * **Prefix Filtering:** Does it check for the `final_video_` prefix (generated files) vs `bg_` prefix (source assets)?
    * **Folder Isolation:** Are generated files stored in a `temp/` folder while assets stay in `assets/`? (This is the safest architecture).

## 2. Concurrency & Locking Check
* **Open File Handles:** If the user refreshes *while* `ffmpeg` is writing the video, `os.remove()` will crash on Windows (PermissionError).
    * **Requirement:** The code must use `try...except PermissionError: pass` or similar to handle locked files gracefully.
* **Session Isolation:** Does the cleanup delete *all* `.png` files? If User A refreshes, does it delete User B's chart?
    * **Requirement:** Deletion should ideally be based on a `session_id` or specific filenames associated with that user request.

## 3. Required Output for This Audit
If you find ANY risk to the `assets/` folder, mark it as **CRITICAL**.

| Risk Level | File | Line | Issue | Fix |
| :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | `backend/cleanup.py` | 12 | `os.unlink(path)` inside loop deletes everything in root. | Add `if 'bg_' not in filename:` check. |
| **MAJOR** | `backend/main.py` | 45 | Cleanup crashes if file is open. | Wrap in `try/except`. |
| **SAFE** | `backend/utils.py` | 88 | Logic correctly skips `assets/` folder. | N/A |