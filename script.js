// Stores the active poem while the user works with it.
let activePoemId = null;

// Uses this key to save and reload the poem library in this browser.
const STORAGE_KEY = "versecraft_library_v2";

// Finds the important HTML elements once so they can be reused.
const form = document.getElementById("poemForm");
const statusLine = document.getElementById("status");
const poemTitle = document.getElementById("poemTitle");
const poemBody = document.getElementById("poemBody");
const resultContent = document.getElementById("resultContent");
const emptyState = document.getElementById("emptyState");
const versionList = document.getElementById("versionList");
const libraryGrid = document.getElementById("libraryGrid");

// Offers several example inputs for the Surprise Me button.
const presets = [
  { subject: "a dreamer who loves rainy evenings", style: "couplets", mood: "hopeful", theme: "dreams", keywords: "rain, courage, stars" },
  { subject: "two friends growing up together", style: "free", mood: "reflective", theme: "friendship", keywords: "laughter, memories" },
  { subject: "a curious traveller beneath a moonlit sky", style: "haiku", mood: "calm", theme: "nature", keywords: "moonlight, wind" },
  { subject: "someone learning to love themselves", style: "ode", mood: "romantic", theme: "self", keywords: "kindness, strength" }
];

// Reads poems from browser storage and handles damaged storage safely.
function getLibrary() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(saved) ? saved : [];
  } catch (error) {
    return [];
  }
}

// Writes the whole poem library back into browser storage.
function saveLibrary(library) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(library));
    return true;
  } catch (error) {
    statusLine.textContent = "Browser storage is full or unavailable. Download your poem to keep a copy.";
    return false;
  }
}

// Picks one random item from an array.
function pick(items) {
  return items[Math.floor(Math.random() * items.length)];
}

// Counts syllables approximately; English pronunciation can vary.
function countSyllables(word) {
  const cleaned = word.toLowerCase().replace(/[^a-z]/g, "");
  if (!cleaned) return 0;
  if (cleaned.length <= 3) return 1;
  const withoutSilentE = cleaned.replace(/e$/, "");
  const groups = withoutSilentE.match(/[aeiouy]+/g);
  return Math.max(1, groups ? groups.length : 1);
}

// Builds a line with an approximate target syllable count.
function fitSyllables(words, target) {
  const parts = words.split(/\s+/);
  let result = [];
  let total = 0;
  for (const part of parts) {
    const next = countSyllables(part);
    if (total + next > target && result.length > 0) break;
    result.push(part);
    total += next;
    if (total >= target) break;
  }
  while (total < target) {
    result.push("softly");
    total += 2;
  }
  return result.join(" ");
}

// Supplies lines for different moods.
function moodBank(mood) {
  const bank = {
    hopeful: ["A small new light is learning how to glow", "The road unfolds wherever brave hearts go", "Tomorrow hums a bright and open tune", "New flowers wake beneath a patient moon"],
    romantic: ["Your name is warmth the quiet evenings know", "Two distant stars can share one gentle glow", "The heart finds home in little things you do", "The world turns soft beneath a sky of blue"],
    calm: ["The morning lays its gold upon the trees", "A quiet thought moves gently with the breeze", "The river carries worries to the sea", "The day unfolds in perfect harmony"],
    playful: ["The moon put on its shoes and danced", "The sleepy stars all cheered and pranced", "A cloud forgot its way back home", "And asked the wind where it should roam"],
    reflective: ["The past leaves footprints in the sand", "We learn to grow by where we stand", "Each passing hour has something new to show", "The deepest roots are where the quiet waters flow"],
    melancholic: ["The rain keeps letters on the windowpane", "Some lovely things are touched by gentle rain", "A fading light still leaves a tender hue", "And quiet skies can hold a world of blue"]
  };
  return bank[mood] || bank.hopeful;
}

// Supplies lines for different themes.
function themeBank(theme) {
  const bank = {
    life: ["Life turns its pages, one day at a time", "Each little step can make a mountain climb"],
    friendship: ["A friend is shelter when the skies turn grey", "A shared old laugh can brighten any day"],
    love: ["Love is a lantern glowing through the night", "A gentle hand can make the whole world bright"],
    birthday: ["Another year, another sky to see", "May kinder days arrive abundantly"],
    dreams: ["Keep every dream like fire in your hands", "The future grows where brave intention stands"],
    nature: ["The trees lean close to hear the rivers sing", "The earth remembers every early spring"],
    self: ["Be kind to all the selves you had to be", "Your own becoming sets your spirit free"],
    gratitude: ["Count little joys like treasures in the rain", "A thankful heart can make the simple gain"]
  };
  return bank[theme] || bank.life;
}

// Selects an ending word for a line to help create a rhyme pair.
function rhymeWord(seed) {
  const endings = {
    glow: ["show", "flow", "know", "grow"],
    day: ["way", "stay", "play", "away"],
    light: ["bright", "night", "sight", "flight"],
    blue: ["true", "new", "you", "through"],
    sky: ["high", "by", "fly", "why"],
    rain: ["again", "remain", "chain", "plain"]
  };
  const key = seed.toLowerCase();
  return pick(endings[key] || ["glow", "day", "light", "blue"]);
}

// Adds optional figures of speech to the poem.
function addFigures(lines, figures, keyword) {
  const word = keyword || "hope";
  if (figures.includes("metaphor")) lines.push(`A ${word} is a lantern the heart carries home.`);
  if (figures.includes("simile")) lines.push(`Like a river of stars, each new thought starts to flow.`);
  if (figures.includes("personification")) lines.push("The patient stars lean closer to listen.");
  if (figures.includes("alliteration")) lines.push("Soft silver stories settle in the soul.");
  return lines;
}

// Creates a personalized poem from selected writing patterns.
function makePoem(details, versionNumber, revision) {
  const mood = moodBank(details.mood);
  const theme = themeBank(details.theme);
  const person = details.subject;
  const keyword = details.keywords || "bright possibilities";
  let lines = [];

  if (details.style === "haiku") {
    // Uses approximate 5-7-5 syllable targets for a haiku-inspired result.
    const haikuWords = [
      `${keyword} meets the dawn`,
      `${person} walks through the quiet morning`,
      `New dreams softly bloom`
    ];
    lines = [
      fitSyllables(haikuWords[0], 5),
      fitSyllables(haikuWords[1], 7),
      fitSyllables(haikuWords[2], 5)
    ];
  } else if (details.style === "limerick") {
    // Uses a playful five-line limerick-inspired pattern.
    lines = [
      `There once was ${person} one day,`,
      `Who followed ${keyword} along the way,`,
      "With a grin and a cheer,",
      "They welcomed the year,",
      "And danced as the clouds rolled away."
    ];
  } else if (details.style === "couplets") {
    // Places two-line rhyming pairs together.
    lines = [
      `${person}, your story is learning to glow,`,
      `With ${keyword}, you find new ways to grow.`,
      mood[0] + ",",
      mood[1] + ",",
      theme[0] + ",",
      theme[1] + "."
    ];
  } else if (details.style === "ode") {
    // Begins like an ode, as a small celebration of the subject.
    lines = [
      `O ${person}, bright thread in the day,`,
      mood[0] + ",",
      `With ${keyword} lighting the way,`,
      theme[0] + ",",
      mood[1] + ",",
      "May wonder walk beside you every day."
    ];
  } else {
    // Uses free verse to combine the selected subject, mood, and theme.
    lines = [
      `${person}, beneath a wide and waiting sky,`,
      mood[0] + ",",
      `With ${keyword} woven softly through the air,`,
      theme[0] + ",",
      mood[1] + ",",
      theme[1] + "."
    ];
  }

  // Applies a small change when the user requests a revision.
  if (revision && revision.trim()) {
    lines.push(`And let this feeling remain: ${revision.trim()}.`);
  }

  // Adds selected figures of speech to the end of the poem.
  lines = addFigures(lines, details.figures, keyword);

  // Uses a larger title list so repeated generations feel less repetitive.
  const titles = ["Where the Light Begins", "A Page of Possibility", "The Shape of a Dream",
    "Letters to Tomorrow", "A Little More Like You", "The Sky Within"];
  const title = pick(titles);
  return { title, text: lines.join("\n"), createdAt: new Date().toISOString(), version: versionNumber };
}

// Reads the form and returns a clean object containing the user's choices.
function readForm() {
  return {
    subject: document.getElementById("subject").value.trim(),
    style: document.getElementById("style").value,
    mood: document.getElementById("mood").value,
    theme: document.getElementById("theme").value,
    keywords: document.getElementById("keywords").value.trim(),
    figures: Array.from(document.querySelectorAll("#figureChoices input:checked")).map(item => item.value)
  };
}

// Displays the selected poem in the preview and refreshes its draft history.
function showPoem(poem, selectedVersion = null) {
  activePoemId = poem.id;
  const version = selectedVersion || poem.versions[poem.versions.length - 1];
  poemTitle.value = version.title;
  poemBody.value = version.text;
  resultContent.classList.remove("hidden");
  emptyState.classList.add("hidden");
  document.getElementById("draftBadge").textContent = `${poem.versions.length} draft${poem.versions.length === 1 ? "" : "s"}`;
  const syllables = poem.details.style === "haiku" ? " · approximate syllable pattern" : "";
  document.getElementById("poemDetails").textContent =
    `${poem.details.style} · ${poem.details.mood} · ${version.text.trim().split(/\s+/).length} words${syllables}`;
  drawVersionHistory(poem);
}

// Creates clickable draft history items.
function drawVersionHistory(poem) {
  versionList.replaceChildren();
  poem.versions.forEach((version, index) => {
    const row = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = `Draft ${index + 1}: ${version.title}`;
    button.addEventListener("click", () => showPoem(poem, version));
    row.appendChild(button);
    versionList.appendChild(row);
  });
}

// Draws the saved poem gallery using safe text elements.
function renderLibrary() {
  const poems = getLibrary();
  document.getElementById("poemCount").textContent = `${poems.length} poem${poems.length === 1 ? "" : "s"}`;
  libraryGrid.replaceChildren();

  if (poems.length === 0) {
    const empty = document.createElement("div");
    empty.className = "library-empty";
    empty.textContent = "Your saved poems will appear here after you create one.";
    libraryGrid.appendChild(empty);
    return;
  }

  poems.forEach(poem => {
    const card = document.createElement("article");
    card.className = "library-card";
    const title = document.createElement("h3");
    title.textContent = poem.versions[poem.versions.length - 1].title;
    const preview = document.createElement("p");
    preview.textContent = poem.versions[poem.versions.length - 1].text.slice(0, 145) + "…";
    const meta = document.createElement("p");
    meta.className = "card-meta";
    meta.textContent = `${poem.details.style} · ${poem.details.mood} · ${poem.versions.length} draft(s)`;
    const actions = document.createElement("div");
    actions.className = "card-actions";

    const openButton = document.createElement("button");
    openButton.className = "button button-soft";
    openButton.type = "button";
    openButton.textContent = "Open";
    openButton.addEventListener("click", () => {
      showPoem(poem);
      document.getElementById("create").scrollIntoView({ behavior: "smooth" });
    });

    const deleteButton = document.createElement("button");
    deleteButton.className = "button button-soft";
    deleteButton.type = "button";
    deleteButton.textContent = "Delete";
    deleteButton.addEventListener("click", () => askDelete(poem.id));

    actions.append(openButton, deleteButton);
    card.append(title, preview, meta, actions);
    libraryGrid.appendChild(card);
  });
}

// Saves a new poem and adds it to the gallery.
function createNewPoem(details) {
  const firstDraft = makePoem(details, 1, "");
  const poem = {
    id: `poem-${Date.now()}-${Math.floor(Math.random() * 100000)}`,
    details,
    versions: [{ title: firstDraft.title, text: firstDraft.text, createdAt: firstDraft.createdAt }]
  };
  const library = getLibrary();
  library.unshift(poem);
  if (saveLibrary(library)) {
    showPoem(poem);
    renderLibrary();
    statusLine.textContent = "Your poem has been created and saved in this browser.";
  }
}

// Handles the Generate button.
form.addEventListener("submit", event => {
  event.preventDefault();
  const details = readForm();
  if (details.subject.length < 2) {
    statusLine.textContent = "Please enter at least two characters for the subject.";
    return;
  }
  createNewPoem(details);
});

// Fills the form with a random sample idea.
document.getElementById("surpriseBtn").addEventListener("click", () => {
  const preset = pick(presets);
  document.getElementById("subject").value = preset.subject;
  document.getElementById("style").value = preset.style;
  document.getElementById("mood").value = preset.mood;
  document.getElementById("theme").value = preset.theme;
  document.getElementById("keywords").value = preset.keywords;
  statusLine.textContent = "A sample idea is ready. Change anything you like, then generate.";
  document.getElementById("create").scrollIntoView({ behavior: "smooth" });
});

// Finds the active poem in the saved collection.
function getActivePoem() {
  return getLibrary().find(poem => poem.id === activePoemId) || null;
}

// Saves manual edits as another version rather than erasing the earlier draft.
document.getElementById("saveBtn").addEventListener("click", () => {
  const poem = getActivePoem();
  const title = poemTitle.value.trim();
  const text = poemBody.value.trim();
  if (!poem || !title || !text) {
    statusLine.textContent = "Enter both a title and poem text before saving.";
    return;
  }
  poem.versions.push({ title, text, createdAt: new Date().toISOString() });
  const library = getLibrary();
  const index = library.findIndex(item => item.id === poem.id);
  library[index] = poem;
  if (saveLibrary(library)) {
    showPoem(poem);
    renderLibrary();
    statusLine.textContent = "Your edits have been saved as a new draft.";
  }
});

// Creates a fresh version using the current poem's original choices and revision note.
document.getElementById("regenerateBtn").addEventListener("click", () => {
  const poem = getActivePoem();
  if (!poem) return;
  const note = document.getElementById("revisionNote").value.trim();
  const next = makePoem(poem.details, poem.versions.length + 1, note);
  poem.versions.push({ title: next.title, text: next.text, createdAt: next.createdAt });
  const library = getLibrary();
  const index = library.findIndex(item => item.id === poem.id);
  library[index] = poem;
  if (saveLibrary(library)) {
    showPoem(poem);
    renderLibrary();
    document.getElementById("revisionNote").value = "";
    statusLine.textContent = "A new version has been created and saved.";
  }
});

// Copies the current title and poem using the browser clipboard feature.
document.getElementById("copyBtn").addEventListener("click", async () => {
  const content = `${poemTitle.value}\n\n${poemBody.value}`;
  try {
    await navigator.clipboard.writeText(content);
    statusLine.textContent = "Poem copied to your clipboard.";
  } catch (error) {
    statusLine.textContent = "Clipboard is blocked here. Select the poem text and copy it manually.";
  }
});

// Shares the poem through the device share menu when the browser supports it.
document.getElementById("shareBtn").addEventListener("click", async () => {
  const content = `${poemTitle.value}\n\n${poemBody.value}`;
  if (navigator.share) {
    try {
      await navigator.share({ title: poemTitle.value, text: content });
      statusLine.textContent = "Share menu opened.";
    } catch (error) {
      if (error.name !== "AbortError") statusLine.textContent = "Sharing was not available. You can copy the poem instead.";
    }
  } else {
    try {
      await navigator.clipboard.writeText(content);
      statusLine.textContent = "This browser has no share menu, so the poem was copied instead.";
    } catch (error) {
      statusLine.textContent = "Sharing and clipboard are unavailable in this browser.";
    }
  }
});

// Creates a downloadable file in the browser without a server.
function downloadFile(filename, content, type) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

// Downloads the poem as a plain text file.
document.getElementById("textBtn").addEventListener("click", () => {
  downloadFile("my-versecraft-poem.txt", `${poemTitle.value}\n\n${poemBody.value}`, "text/plain;charset=utf-8");
  statusLine.textContent = "TXT file downloaded.";
});

// Downloads the poem as a Markdown file.
document.getElementById("markdownBtn").addEventListener("click", () => {
  downloadFile("my-versecraft-poem.md", `# ${poemTitle.value}\n\n${poemBody.value}`, "text/markdown;charset=utf-8");
  statusLine.textContent = "Markdown file downloaded.";
});

// Opens the browser print dialog; choose Save as PDF in the destination list.
document.getElementById("printBtn").addEventListener("click", () => window.print());

// Stores the poem ID before asking the user to confirm deletion.
let poemToDelete = null;
function askDelete(id) {
  poemToDelete = id;
  document.getElementById("deleteDialog").showModal();
}

// Closes the delete confirmation without removing anything.
document.getElementById("cancelDeleteBtn").addEventListener("click", () => {
  poemToDelete = null;
  document.getElementById("deleteDialog").close();
});

// Removes the selected poem only after the user confirms.
document.getElementById("confirmDeleteBtn").addEventListener("click", () => {
  if (!poemToDelete) return;
  const remaining = getLibrary().filter(poem => poem.id !== poemToDelete);
  saveLibrary(remaining);
  if (activePoemId === poemToDelete) {
    activePoemId = null;
    resultContent.classList.add("hidden");
    emptyState.classList.remove("hidden");
    document.getElementById("draftBadge").textContent = "Waiting for words";
  }
  poemToDelete = null;
  document.getElementById("deleteDialog").close();
  renderLibrary();
  statusLine.textContent = "The poem was removed from this browser.";
});

// Restores the poem gallery and latest poem after a page refresh.
function startApp() {
  const library = getLibrary();
  renderLibrary();
  if (library.length > 0) showPoem(library[0]);
}
startApp();
