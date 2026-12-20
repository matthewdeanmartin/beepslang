// Small enhancements on top of plain links and tables. Built by Hugo's esbuild for ES2020 browsers.

let player = null;
let playing = null;

function stop() {
  if (player) {
    player.pause();
  }
  if (playing) {
    playing.classList.remove("is-playing");
    playing = null;
  }
}

// Play [data-beep] links in place, one sound at a time. Without JavaScript they simply open the audio file.
document.addEventListener("click", (event) => {
  const link = event.target instanceof Element ? event.target.closest("[data-beep]") : null;
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey) {
    return;
  }
  event.preventDefault();
  const wasPlaying = playing === link;
  stop();
  if (wasPlaying) {
    return;
  }
  player = new Audio(link.getAttribute("href"));
  playing = link;
  link.classList.add("is-playing");
  player.addEventListener("ended", stop, { once: true });
  // play() returns a promise in current browsers; a refusal (autoplay rules) just resets the button.
  const started = player.play();
  if (started && typeof started.catch === "function") {
    started.catch(stop);
  }
});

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
