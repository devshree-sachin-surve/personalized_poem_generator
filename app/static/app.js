let currentPoem = null;

const presets = [
  { character: "a weary traveler in autumn", poem_type: "sonnet", rhyme_scheme: "ABAB", tone: "reflective" },
  { character: "a midnight coder watching rain", poem_type: "haiku", rhyme_scheme: "FREE", tone: "calm" },
  { character: "a clumsy pirate searching for coffee", poem_type: "limerick", rhyme_scheme: "AABBA", tone: "playful" },
];

const form = document.getElementById("poemForm");
const statusMsg = document.getElementById("statusMsg");
const metaBar = document.getElementById("metaBar");
const poemTitle = document.getElementById("poemTitle");
const poemText = document.getElementById("poemText");
const warningsBox = document.getElementById("warningsBox");
const regenFeedback = document.getElementById("regenFeedback");

const saveEditBtn = document.getElementById("saveEditBtn");
const regenBtn = document.getElementById("regenBtn");
const pdfBtn = document.getElementById("pdfBtn");
const txtBtn = document.getElementById("txtBtn");
const mdBtn = document.getElementById("mdBtn");

function renderPoem(data) {
  currentPoem = data;
  poemTitle.value = data.title;
  poemText.value = data.poem;
  metaBar.textContent = `ID: ${data.poem_id} • v${data.version} • ${data.stanzas} stanza(s) • ${data.word_count} words • ${data.source}`;
  if (data.warnings && data.warnings.length) {
    warningsBox.textContent = data.warnings.join(" | ");
    warningsBox.classList.remove("hidden");
  } else {
    warningsBox.classList.add("hidden");
  }
  [saveEditBtn, regenBtn, pdfBtn, txtBtn, mdBtn].forEach(b => b.disabled = false);
}

document.getElementById("presetBtn").addEventListener("click", () => {
  const p = presets[Math.floor(Math.random() * presets.length)];
  document.getElementById("character").value = p.character;
  document.getElementById("poemType").value = p.poem_type;
  document.getElementById("rhymeScheme").value = p.rhyme_scheme;
  document.getElementById("tone").value = p.tone;
});

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  statusMsg.textContent = "Crafting stanzas...";
  const figures = Array.from(document.querySelectorAll("#figuresGroup input:checked")).map(i => i.value);
  const payload = {
    character: document.getElementById("character").value,
    poem_type: document.getElementById("poemType").value,
    figures_of_speech: figures,
    rhyme_scheme: document.getElementById("rhymeScheme").value,
    tone: document.getElementById("tone").value || "reflective",
  };
  try {
    const res = await fetch("/api/poem", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `Error ${res.status}`);
    renderPoem(data);
    statusMsg.textContent = "Generated successfully!";
  } catch (err) {
    statusMsg.textContent = `Error: ${err.message}`;
  }
});

saveEditBtn.addEventListener("click", async () => {
  if (!currentPoem) return;
  statusMsg.textContent = "Saving new version...";
  const res = await fetch(`/api/poem/${currentPoem.poem_id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: poemTitle.value, poem: poemText.value }),
  });
  const data = await res.json();
  if (res.ok) {
    renderPoem(data);
    statusMsg.textContent = `Saved as v${data.version}.`;
  } else {
    statusMsg.textContent = `Error: ${data.detail || res.status}`;
  }
});

regenBtn.addEventListener("click", async () => {
  if (!currentPoem) return;
  statusMsg.textContent = "Regenerating with feedback...";
  const res = await fetch("/api/poem/regenerate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ parent_poem_id: currentPoem.poem_id, feedback: regenFeedback.value }),
  });
  const data = await res.json();
  if (res.ok) {
    renderPoem(data);
    regenFeedback.value = "";
    statusMsg.textContent = `Regenerated draft v${data.version}!`;
  } else {
    statusMsg.textContent = `Error: ${data.detail || res.status}`;
  }
});

pdfBtn.addEventListener("click", async () => {
  if (!currentPoem) return;
  statusMsg.textContent = "Building editorial PDF...";
  const res = await fetch("/api/poem/export/pdf", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title: poemTitle.value,
      poem: poemText.value,
      character: currentPoem.character,
      poem_type: currentPoem.poem_type,
      rhyme_scheme: currentPoem.rhyme_scheme,
      figures_of_speech: currentPoem.figures_of_speech,
      tone: currentPoem.tone,
      version: currentPoem.version,
    }),
  });
  if (!res.ok) {
    statusMsg.textContent = "PDF export failed.";
    return;
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${(poemTitle.value || "poem").replace(/[^a-z0-9]/gi, "_")}.pdf`;
  a.click();
  URL.revokeObjectURL(url);
  statusMsg.textContent = "PDF downloaded.";
});

txtBtn.addEventListener("click", () => {
  const blob = new Blob([`${poemTitle.value}\n\n${poemText.value}`], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "poem.txt";
  a.click();
  URL.revokeObjectURL(url);
});

mdBtn.addEventListener("click", async () => {
  const md = `# ${poemTitle.value}\n\n${poemText.value}`;
  await navigator.clipboard.writeText(md);
  statusMsg.textContent = "Copied Markdown to clipboard.";
});
