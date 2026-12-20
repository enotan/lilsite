async function playAscii(target, url) {
  const response = await fetch(url);
  if (!response.ok) return;
  const { cols, palette, delays, frames } = await response.json();

  const html = frames.map(({ chars, colors }) => {
    let out = "";
    for (let row = 0; row < chars.length; row += cols) {
      let i = row;
      while (i < row + cols) {
        const color = colors[i];
        let j = i;
        while (j < row + cols && colors[j] === color) j++;
        out += `<span style="color:${palette[parseInt(color, 16)]}">${chars.slice(i, j)}</span>`;
        i = j;
      }
      out += "\n";
    }
    return out;
  });

  let frame = 0;
  function next() {
    target.innerHTML = html[frame];
    setTimeout(next, delays[frame]);
    frame = (frame + 1) % html.length;
  }
  next();
}

playAscii(document.getElementById("beatrice-ascii"), "/ascii/beatrice.json");
