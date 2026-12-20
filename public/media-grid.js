const mediaGrid = document.getElementById("media");

for (const item of media) {
  const card = document.createElement("div");
  card.className = "media-item";

  const link = document.createElement("a");
  link.href = `https://neodb.social/${item.neodb}`;
  link.target = "_blank";
  link.rel = "noopener noreferrer";

  const img = document.createElement("img");
  img.src = item.cover;
  img.alt = item.name;
  img.loading = "lazy";
  link.appendChild(img);

  const name = document.createElement("p");
  name.className = "media-name";
  name.textContent = item.name;

  card.append(link, name);
  mediaGrid.appendChild(card);
}
