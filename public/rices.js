const riceGrid = document.getElementById("rice-grid");

async function loadRices() {
  const response = await fetch("/api/rices");
  if (!response.ok) return;
  const files = await response.json();

  for (const file of files) {
    const src = `/rices/${encodeURIComponent(file)}`;

    const link = document.createElement("a");
    link.href = src;
    link.target = "_blank";
    link.rel = "noopener noreferrer";

    const img = document.createElement("img");
    img.src = src;
    img.alt = file;
    img.loading = "lazy";

    link.appendChild(img);
    riceGrid.appendChild(link);
  }
}

loadRices();
