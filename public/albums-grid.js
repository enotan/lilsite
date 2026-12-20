const grid = document.getElementById("album-grid");

albums.forEach((album) => {
  const cover = `https://coverartarchive.org/release/${album.mbid}/front-500`;
  const link = `https://musicbrainz.org/release/${album.mbid}`;
  grid.innerHTML += `
    <div class="album">
      <a href="${link}" target="_blank" rel="noopener noreferrer">
        <img src="${cover}" alt="${album.name}">
      </a>

      <p class="album-name">${album.name}</p>
      <p class="album-artist">${album.artist}</p>
    </div>
  `;
});
