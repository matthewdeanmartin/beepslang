// Small enhancements on top of plain links and tables. Built by Hugo's esbuild for ES2020 browsers.
//
// All sound goes through ONE <audio> element. iOS Safari only lets a page play sound that starts from a tap;
// reusing the element the tap unlocked lets "word by word" carry on to the next word by itself.

const audio = new Audio();
audio.preload = "auto";

let session = 0; // bumped on every stop, so a running sequence knows it was cancelled
let active = null; // the play control that is lit up
let frame = 0; // requestAnimationFrame id for highlighting during fluid playback

function wordsOf(figure) {
  return figure ? Array.from(figure.querySelectorAll(".gloss__word[data-audio]")) : [];
}

function highlight(figure, current) {
  for (const word of figure.querySelectorAll(".gloss__word")) {
    word.classList.toggle("is-current", word === current);
  }
}

function stop() {
  session += 1;
  audio.pause();
  cancelAnimationFrame(frame);
  if (active) {
    active.classList.remove("is-playing");
    active.removeAttribute("aria-pressed");
    const figure = active.closest("[data-sentence]");
    if (figure) {
      highlight(figure, null);
    }
    active = null;
  }
}

function light(control) {
  active = control;
  control.classList.add("is-playing");
  control.setAttribute("aria-pressed", "true");
}

// Resolves when the clip ends, fails, or someone stops playback.
function playClip(url) {
  return new Promise((resolve) => {
    const done = () => {
      audio.removeEventListener("ended", done);
      audio.removeEventListener("pause", done);
      audio.removeEventListener("error", done);
      resolve();
    };
    audio.addEventListener("ended", done);
    audio.addEventListener("pause", done);
    audio.addEventListener("error", done);
    audio.src = url;
    const started = audio.play();
    if (started && typeof started.catch === "function") {
      started.catch(done);
    }
  });
}

function wait(seconds, mine) {
  return new Promise((resolve) => {
    const started = performance.now();
    const tick = () => {
      if (mine !== session || performance.now() - started >= seconds * 1000) {
        resolve();
      } else {
        setTimeout(tick, 50);
      }
    };
    tick();
  });
}

// Whole sentence, fluently, lighting up each word while it sounds.
async function playFluid(link) {
  const figure = link.closest("[data-sentence]");
  const words = wordsOf(figure).map((el) => [el, Number(el.dataset.start), Number(el.dataset.end)]);
  light(link);
  const mine = session;
  const follow = () => {
    if (mine !== session) {
      return;
    }
    const now = audio.currentTime;
    const current = words.find(([, start, end]) => now >= start && now < end + 0.08);
    highlight(figure, current ? current[0] : null);
    frame = requestAnimationFrame(follow);
  };
  if (words.length) {
    frame = requestAnimationFrame(follow);
  }
  await playClip(link.getAttribute("href"));
  if (mine === session) {
    stop();
  }
}

// Each word's own clip in turn, with a pause between, lighting up the word being played.
async function playSteps(button) {
  const figure = button.closest("[data-sentence]");
  const gapSelect = figure.querySelector("[data-gap]");
  const gap = gapSelect ? Number(gapSelect.value) : 0.7;
  light(button);
  const mine = session;
  for (const word of wordsOf(figure)) {
    if (mine !== session) {
      return;
    }
    highlight(figure, word);
    await playClip(word.dataset.audio);
    await wait(gap, mine);
  }
  if (mine === session) {
    stop();
  }
}

document.addEventListener("click", (event) => {
  const target = event.target instanceof Element ? event.target : null;
  const link = target && target.closest("[data-beep]");
  const steps = target && target.closest("[data-steps]");
  if (link && (event.ctrlKey || event.metaKey || event.shiftKey)) {
    return; // let people open or download the file
  }
  const control = link || steps;
  if (!control) {
    return;
  }
  event.preventDefault();
  const again = control === active;
  stop();
  if (again) {
    return; // a second press stops
  }
  if (link) {
    playFluid(link);
  } else {
    playSteps(steps);
  }
});

// Controls that only work with JavaScript stay hidden without it.
for (const element of document.querySelectorAll("[data-needs-js]")) {
  element.hidden = false;
}

// Filter the rows of a table as you type into an input with data-filter="#table-id".
for (const input of document.querySelectorAll("input[data-filter]")) {
  const table = document.querySelector(input.dataset.filter);
  if (!table) {
    continue;
  }
  const rows = Array.from(table.tBodies[0].rows, (row) => [row, row.textContent.toLowerCase()]);
  input.addEventListener("input", () => {
    const query = input.value.trim().toLowerCase();
    for (const [row, text] of rows) {
      row.hidden = query !== "" && !text.includes(query);
    }
  });
}
