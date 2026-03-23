---
description: Push all changes to GitHub with an auto-generated commit message summarizing the day's work
---

# Git Push Workflow

This workflow stages all changes, generates a descriptive commit message, and pushes to GitHub.

## Steps

1. Navigate to the project directory and check current git status:
// turbo
```
cd "c:\AI Models\ResumeAnalyzer" && git status
```

2. Review the changed files and generate a summary. Look at what files were added, modified, or deleted to understand the scope of changes.
// turbo
```
cd "c:\AI Models\ResumeAnalyzer" && git diff --stat
```

3. Stage all changes:
```
cd "c:\AI Models\ResumeAnalyzer" && git add -A
```

4. Create a commit with a descriptive message. The message should:
   - Start with a category prefix: `feat:`, `fix:`, `refactor:`, `docs:`, `chore:`
   - Summarize ALL changes made in the session in the first line (max 72 chars)
   - Add bullet points in the body for each significant change
   - Example format:
```
cd "c:\AI Models\ResumeAnalyzer" && git commit -m "feat: add auto-labeling script for resume NER data" -m "- Add scripts/auto_labeler.py with 9 entity label detection" -m "- Add config/labeler_constants.py with all constants extracted" -m "- Generate pre-annotated data for 254 resumes (21099 annotations)"
```
   **IMPORTANT**: Read the staged diff to write an accurate commit message. Do NOT use placeholder text.

5. Push to GitHub on the **current active branch** (auto-detected):
```
cd "c:\AI Models\ResumeAnalyzer" && git push origin HEAD
```
   `HEAD` automatically resolves to whatever branch is currently checked out — no need to know the branch name.

6. Confirm the push was successful by checking the latest commit:
// turbo
```
cd "c:\AI Models\ResumeAnalyzer" && git log -1 --oneline && echo "Pushed to branch:" && git branch --show-current
```
