const sampleResume = `Alex Chen
Backend and AI Application Engineer
4 years experience building Python services, FastAPI APIs, data applications, and Dockerized deployments.

Skills: Python, FastAPI, SQL, PostgreSQL, Docker, GitHub Actions, Testing, JavaScript, Pandas, Product Analytics.

Experience
- Built internal analytics APIs used by product teams to inspect funnel and retention metrics.
- Created automated tests and CI pipelines for Python backend services.
- Designed dashboards that helped non-technical stakeholders compare model output quality.
- Deployed containerized services and monitored latency, errors, and adoption metrics.

Projects
- Resume matching API using TF-IDF ranking, skill extraction, and a browser dashboard.
- Data visualization workflow for public datasets using Python and JavaScript.`;

const resumeText = document.querySelector("#resumeText");
const topK = document.querySelector("#topK");
const analyze = document.querySelector("#analyze");
const loadSample = document.querySelector("#loadSample");
const matches = document.querySelector("#matches");
const learningPlan = document.querySelector("#learningPlan");
const resultStatus = document.querySelector("#resultStatus");
const matchTemplate = document.querySelector("#matchTemplate");

loadSample.addEventListener("click", () => {
  resumeText.value = sampleResume;
  resumeText.focus();
});

analyze.addEventListener("click", async () => {
  const text = resumeText.value.trim();
  if (text.length < 20) {
    resultStatus.textContent = "Paste at least a few lines of resume text.";
    return;
  }

  analyze.disabled = true;
  analyze.textContent = "Analyzing...";
  resultStatus.textContent = "Scoring resume against current roles...";

  try {
    const response = await fetch("/api/match", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ resume_text: text, top_k: Number(topK.value) }),
    });
    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }
    const data = await response.json();
    renderProfile(data.profile);
    renderMatches(data.matches);
    renderPlan(data.learning_plan);
    resultStatus.textContent = `${data.matches.length} roles ranked with skill-gap analysis.`;
  } catch (error) {
    resultStatus.textContent = error.message;
  } finally {
    analyze.disabled = false;
    analyze.textContent = "Analyze Match";
  }
});

function renderProfile(profile) {
  document.querySelector("#profileName").textContent = profile.name;
  document.querySelector("#profileHeadline").textContent = profile.headline;
  document.querySelector("#skillCount").textContent = profile.skills.length;
  document.querySelector("#years").textContent = profile.years_experience;
  renderChips(document.querySelector("#skills"), profile.skills, "chip");
}

function renderMatches(items) {
  matches.innerHTML = "";
  for (const item of items) {
    const node = matchTemplate.content.cloneNode(true);
    node.querySelector(".company").textContent = item.job.company;
    node.querySelector("h3").textContent = item.job.title;
    node.querySelector(".meta").textContent = `${item.job.location} | ${item.job.level} | ${item.job.salary_range}`;
    node.querySelector(".score").textContent = Math.round(item.score);
    node.querySelector(".description").textContent = item.job.description;
    renderChips(node.querySelector(".matched"), item.matched_skills, "chip");
    renderChips(
      node.querySelector(".missing"),
      item.missing_skills.map((gap) => gap.skill),
      "chip missing",
      item.missing_skills,
    );
    const highlights = node.querySelector(".highlights");
    for (const highlight of item.highlights) {
      const li = document.createElement("li");
      li.textContent = highlight;
      highlights.appendChild(li);
    }
    matches.appendChild(node);
  }
}

function renderPlan(items) {
  learningPlan.innerHTML = "";
  for (const item of items) {
    const article = document.createElement("article");
    article.className = "plan-item";
    article.innerHTML = `<h3></h3><p></p><ul></ul>`;
    article.querySelector("h3").textContent = item.title;
    article.querySelector("p").textContent = item.focus;
    const list = article.querySelector("ul");
    for (const resource of item.resources) {
      const li = document.createElement("li");
      li.textContent = resource;
      list.appendChild(li);
    }
    learningPlan.appendChild(article);
  }
}

function renderChips(target, values, className, metadata = []) {
  target.innerHTML = "";
  if (!values.length) {
    const empty = document.createElement("span");
    empty.className = "chip";
    empty.textContent = "None";
    target.appendChild(empty);
    return;
  }
  values.forEach((value, index) => {
    const chip = document.createElement("span");
    const priority = metadata[index]?.priority === "high" ? " high" : "";
    chip.className = `${className}${priority}`;
    chip.textContent = value;
    target.appendChild(chip);
  });
}

resumeText.value = sampleResume;
