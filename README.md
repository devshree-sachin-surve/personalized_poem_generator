# ✨ VerseCraft – Personalized Poem Generator

**Turn your feelings and ideas into poetry.**

🌐 **Live Website:** [Open VerseCraft](https://devshree-sachin-surve.github.io/personalized_poem_generator/)

📂 **GitHub Repository:** [View Source Code](https://github.com/devshree-sachin-surve/personalized_poem_generator)

---

## 📖 About the Project

VerseCraft is a browser-based personalized poem generator that helps users create poems based on their selected mood, theme, writing style, and optional literary devices.

Instead of generating generic poems, VerseCraft allows users to customize their poetry experience and make changes to the generated content.

The project uses a rule-based and template-based generation approach with JavaScript. It does not require an external AI API, backend server, or database.

## 🎯 Problem Statement

Writing poetry can be difficult for people who have creative ideas but struggle to find the right words.

VerseCraft provides a simple and interactive platform where users can generate, customize, edit, and save poems according to their preferences.

## 🚀 Features

- **Multiple Poetry Styles:** Generate free verse, haiku-inspired poems, rhyming couplets, limerick-inspired poems, and odes.
- **Mood Selection:** Choose from different moods to influence the tone of your poem.
- **Theme Selection:** Select a theme that matches your thoughts and ideas.
- **Literary Devices:** Include optional literary elements to make poems more expressive.
- **Surprise Me:** Generate a poem using a preset combination of preferences.
- **Edit Poems:** Modify generated poems according to your creativity.
- **Save Drafts:** Save edited poems as separate drafts.
- **Regenerate Poems:** Create another version with an optional revision note.
- **Draft History:** View previously saved poems.
- **Local Library:** Reopen or delete saved poems.
- **Copy and Share:** Copy your poem or use the browser's sharing support where available.
- **Download:** Download poems in TXT or Markdown format.
- **Print / Save as PDF:** Print your poem or save it as a PDF through your browser.
- **Responsive Design:** Use the website on desktop, tablet, and mobile screens.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| HTML5 | Structure of the website |
| CSS3 | Styling, layout, and responsive design |
| JavaScript | Poem generation and interactive functionality |
| Browser Local Storage | Saving poems and drafts locally |
| Git & GitHub | Version control and project hosting |
| GitHub Pages | Deploying the live website |

**Note:** This is a static frontend project. It does not currently use Python, a backend, an external AI model, or an API.

## 🏗️ Project Architecture

The project follows a simple frontend architecture.

```mermaid
flowchart TD
    A[User Opens VerseCraft] --> B[HTML Interface]
    B --> C[Select Mood, Theme and Style]
    C --> D[JavaScript Poem Generator]
    D --> E[Generated Poem]
    E --> F[Edit or Regenerate]
    F --> G[Save Draft]
    G --> H[Browser Local Storage]
    E --> I[Copy, Share or Download]
```

## 📁 Folder Structure

```text
personalized_poem_generator/
│
├── index.html
│
├── style.css
│
├── script.js
│
├── README.md
│
├── requirements.txt
│
├── .gitignore
│
└── .github/
    └── workflows/
        └── ci.yml
```

### File Description

| File / Folder | Description |
|---|---|
| `index.html` | Main structure and content of the website |
| `style.css` | Website design, styling, and responsive layout |
| `script.js` | Poem generation and interactive functionality |
| `README.md` | Project documentation |
| `requirements.txt` | Dependency information |
| `.gitignore` | Specifies files Git should ignore |
| `.github/workflows/ci.yml` | GitHub Actions workflow configuration |

## ▶️ How to Run the Project

### Option 1: Run Locally

1. Download or clone the project repository.
2. Open the project folder.
3. Locate `index.html`.
4. Open `index.html` in your web browser.
5. Start creating personalized poems!

No additional server or API setup is required.

### Option 2: Use the Live Website

You can directly access the deployed application here:

👉 [https://devshree-sachin-surve.github.io/personalized_poem_generator/](https://devshree-sachin-surve.github.io/personalized_poem_generator/)

The website is hosted using GitHub Pages.

## 💾 Data Storage

VerseCraft uses the browser's **Local Storage** to save poems and drafts.

- Saved poems remain available in the same browser on the same device.
- Users can reopen and manage their saved drafts.
- Data is not automatically synchronized across different devices or browsers.
- Clearing browser site data may permanently remove locally saved poems.

## 🧠 What I Learned

While developing VerseCraft, I gained practical experience in:

1. Creating web pages using HTML.
2. Designing responsive interfaces using CSS.
3. Using JavaScript for interactive functionality.
4. Working with functions, conditions, arrays, and objects.
5. Managing user input and dynamically updating website content.
6. Using browser Local Storage to save data.
7. Organizing a project into separate files.
8. Using Git and GitHub for version control.
9. Creating branches and working with Pull Requests.
10. Deploying a static website using GitHub Pages.

## 🔮 Future Improvements

- Integrate an AI-based poem generation API.
- Add more poetry styles and languages.
- Introduce user accounts and cloud-based poem storage.
- Add more customization options for poem structure.
- Allow users to export and organize poetry collections.
- Improve poem generation with more advanced language patterns.

## 👩‍💻 Author

**Devshree Sachin Surve**

Computer Engineering Student

GitHub: [devshree-sachin-surve](https://github.com/devshree-sachin-surve)

---

⭐ If you like this project, consider giving the repository a star!

**VerseCraft – Where Every Feeling Finds Its Words.**
