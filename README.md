# VerseCraft — Personalized Poem Generator

VerseCraft is a responsive, browser-based poetry creator. A visitor chooses a subject, style, mood, theme, personal words, and figures of speech. The website combines built-in writing patterns to create a poem that can be edited, saved, revisited, copied, shared, or downloaded.

## Live demo

After publishing with GitHub Pages, add your live URL here:

`https://YOUR-USERNAME.github.io/YOUR-REPOSITORY/`

## Features

- Five writing patterns: free verse, haiku-inspired, rhyming couplets, limerick-inspired, and ode.
- Six moods and eight themes.
- Optional metaphor, simile, personification, and alliteration.
- Approximate syllable counting for the haiku-inspired style. English syllable counts can vary by pronunciation, so this is an estimate rather than a strict poetry validator.
- Regenerate a new draft and include a revision note.
- Edit a poem and save edits as a new version.
- Draft history for each poem.
- A gallery of saved poems with open and delete actions.
- Copy and share using browser features where supported.
- Download as TXT or Markdown.
- Print / Save as PDF using the browser print dialog.
- Responsive layout for desktop and mobile.
- No API key, Python server, database server, or external package required.

## How poem generation works

This is a template-and-rules-based generator. JavaScript selects lines from built-in collections and combines them with the visitor's input. It does not call an AI model, and it cannot produce unlimited open-ended writing like a hosted language model.

The syllable counter is intentionally approximate. It estimates syllables by counting vowel groups and handling a common silent `e` case. Pronunciation differences mean a haiku line may not always have an exact spoken 5–7–5 count.

## Technology

| Technology | Purpose |
|---|---|
| HTML | Page structure and form fields |
| CSS | Layout, colors, responsive design, print styling |
| JavaScript | Poem creation, editing, history, sharing and downloads |
| Browser localStorage | Stores the poem library on the current device |

No Python packages are needed. `requirements.txt` is included only to explain that this is a static browser project.

## Run locally

1. Download and extract the project.
2. Open `index.html` in a modern browser.
3. Fill in the form and select **Generate my poem**.

You can also open the folder in Visual Studio Code and use its preview option, but no development server is required.

## Folder structure

```text
versecraft-enhanced/
├── index.html
├── style.css
├── script.js
├── README.md
├── requirements.txt
├── .gitignore
└── .github/
    └── workflows/
        └── ci.yml
```

## Publish with GitHub Pages

1. Upload the project files to the root of your GitHub repository.
2. Open the repository's **Settings → Pages**.
3. Under **Build and deployment**, select **Deploy from a branch**.
4. Select `main` and `/ (root)`.
5. Save. GitHub will show the published website URL in the Pages section.

## Privacy and storage

Poems are saved in the browser's `localStorage`. They are not uploaded to a server. The saved library is specific to the current browser and device. Clearing browser site data can remove the saved poems. Use TXT or Markdown download to keep a separate backup.

## Test checklist

1. Submit the form with an empty subject: the browser should ask for a subject.
2. Generate a poem for each of the five styles.
3. Select each mood and theme and confirm the output changes.
4. Select and unselect figures of speech.
5. Regenerate with and without a revision note.
6. Edit a poem and save the edit; confirm a new draft appears.
7. Refresh the page; confirm the library and latest poem return.
8. Open a saved poem from the library.
9. Delete a poem and test both Keep poem and Delete poem.
10. Test Copy, Share, TXT, Markdown, and Print / Save as PDF.
11. Test the layout at phone width and desktop width.

## What I learned

- How an HTML form collects user choices.
- How JavaScript arrays and objects can hold writing patterns.
- How functions divide a program into smaller tasks.
- How event listeners respond to user actions.
- How localStorage saves information in the browser.
- How Blob creates downloadable files.
- How browser sharing and printing work.
- How CSS media queries create responsive layouts.

## Limitations

- This is not AI-generated poetry; it uses curated templates and rules.
- Haiku syllable counts are estimates.
- localStorage does not sync between browsers or devices.
- Browser share support depends on the device and browser. If it is unavailable, the app attempts to copy the poem.
- PDF export uses the browser's print dialog; choose **Save as PDF**.
