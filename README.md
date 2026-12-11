# UX Fieldnotes

A growing UX playbook: our learning and recommendations, explained simply with practical examples and next steps.

**Website:** https://findnavish.github.io/ux-knowledge-base/

## What belongs here

- Original summaries and synthesis of articles we have actually read.
- Source title, authors, publisher, URL, source-page date, and review date.
- Plain-language explanations, practical recommendations, clearly hypothetical examples, and useful next steps.
- A short takeaway first and one compact reference at the end.
- Connections between notes as the library grows.

Do not upload full third-party articles, their images, participant records, private product research, credentials, or personal data. This repository and its website are public. Attribution does not grant permission to reproduce copyrighted work. No affiliation or endorsement by source publishers is implied.

## Add a reading note

1. Read the source and check its attribution and displayed date.
2. Copy `templates/note.json` to `content/notes/a-descriptive-slug.json`.
3. Use a unique lowercase, hyphenated slug. Fill in the source and review dates using `YYYY-MM-DD`.
4. Lead with a short `takeaway`. Write in our own voice, explain unfamiliar terms, and focus on what readers should understand or try. Keep source credit in the reference footer rather than repeating it throughout the guide.
5. Keep provenance in the content: mark each section `source` for source-derived guidance or `application` for our interpretations, examples, and recommendations. These internal labels are not displayed. Never imply that reading-derived recommendations are our own research findings.
6. Reuse existing topic labels when appropriate. Use `paragraphs`, `items`, ordered `steps`, or a `table` with equal-width `headers` and `rows`. Label hypothetical examples clearly and include a brief explanation of the guide's limits.
7. Run the checks and build below. Review the generated site, then commit and push to `main`.

Avoid changing existing slugs: they are published permalinks. If an article changes, update the note and its `reviewed` date; use Git history to preserve the trail.

## Local commands

Python 3.12 or later. No third-party packages, API keys, analytics, remote fonts, or runtime services.

```powershell
python -m unittest discover -s tests -v
python build.py
python -m http.server 8000 --directory dist --bind 127.0.0.1
```

Open `http://127.0.0.1:8000`. Stop the local server with Ctrl+C.

The generator escapes content, validates note metadata, and creates a searchable index and a page for each note. All notes remain readable without JavaScript. Search matches all typed words anywhere in a note and can be combined with a topic filter.

Use the ignored `dist` folder for generated output; do not hand-edit it. The generator does not delete old output, so use a fresh output directory when checking removed or renamed notes:

```powershell
python build.py --output preview-new
```

## Publishing

GitHub Pages is configured to use **GitHub Actions**. The workflow checks the content, builds into a fresh `dist` directory, uploads the Pages artifact, and deploys after each push to `main`. It can also be run manually in the Actions tab. Only the deployment job has Pages-write and identity-token permissions.

Source notes are in `content/notes`; site code is in `build.py` and `assets`. Publishing uses relative links so the site works under a repository path. The note JSON files are the canonical content; the site and search index are generated from them.

## First reading

[UX Research Cheat Sheet](https://www.nngroup.com/articles/ux-research-cheat-sheet/) by Susan Farrell and Maria Rosala, Nielsen Norman Group. Source page dated December 4, 2026; reviewed December 11, 2026.
