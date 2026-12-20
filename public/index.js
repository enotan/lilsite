const VERSION = "0.1.0";
const startTime = Date.now();

function updateTime() {
  const date = new Date();

  document.getElementById("time").textContent = date.toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function updateUptime() {
  const elapsed = Math.floor((Date.now() - startTime) / 1000);

  const minutes = Math.floor(elapsed / 60);
  const seconds = elapsed % 60;

  const format = (n) => String(n).padStart(2, "0");

  document.getElementById("uptime").textContent =
    `UP ${format(minutes)}:${format(seconds)}`;
}

async function updatePing() {
  const start = performance.now();

  try {
    const response = await fetch("/ping.txt", {
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });

    if (!response.ok) throw new Error("Request failed");

    const ping = Math.round(performance.now() - start);

    document.getElementById("ping").textContent = `PING ${ping}ms`;

    document.getElementById("connection").textContent = "NET UP";
  } catch {
    document.getElementById("ping").textContent = "PING --ms";

    document.getElementById("connection").textContent = "NET DOWN";
  }
}

document.getElementById("version").textContent = `v${VERSION}`;

updateTime();
updateUptime();
updatePing();

setInterval(updateTime, 1000);
setInterval(updateUptime, 1000);
setInterval(updatePing, 10000);

window.addEventListener("online", updatePing);
window.addEventListener("offline", updatePing);
