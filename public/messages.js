const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");

const brushSize = document.getElementById("brush-size");
const brushColor = document.getElementById("brush-color");

let drawing = false;

function getPosition(e) {
  const rect = canvas.getBoundingClientRect();

  return [
    ((e.clientX - rect.left) * canvas.width) / rect.width,
    ((e.clientY - rect.top) * canvas.height) / rect.height,
  ];
}

canvas.addEventListener("pointerdown", (e) => {
  drawing = true;
  canvas.setPointerCapture(e.pointerId);

  ctx.beginPath();
  ctx.moveTo(...getPosition(e));
});

canvas.addEventListener("pointermove", (e) => {
  if (!drawing) return;

  ctx.lineWidth = Number(brushSize.value);
  ctx.strokeStyle = brushColor.value;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";

  ctx.lineTo(...getPosition(e));
  ctx.stroke();
});

canvas.addEventListener("pointerup", () => (drawing = false));
canvas.addEventListener("pointercancel", () => (drawing = false));

document.getElementById("clear-canvas").onclick = () => {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
};

async function sendMessage(type, content) {
  const response = await fetch("/api/messages", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ type, content }),
  });

  if (!response.ok) {
    alert("Couldn't send message!");
    return false;
  }

  await loadMessages();
  return true;
}

document.getElementById("send-message").onclick = async () => {
  const input = document.getElementById("message");

  if (!input.value.trim()) return;

  if (await sendMessage("text", input.value.trim())) {
    input.value = "";
  }
};

document.getElementById("send-drawing").onclick = async () => {
  if (await sendMessage("drawing", canvas.toDataURL("image/png"))) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
  }
};

async function loadMessages() {
  const response = await fetch("/api/messages");
  const messages = await response.json();
  const feed = document.getElementById("feed");

  feed.replaceChildren();

  for (const message of messages) {
    const post = document.createElement("div");
    post.className = "guestbook-post";

    const author = document.createElement("small");
    author.textContent = "anonymous";
    post.appendChild(author);

    if (message.type === "drawing") {
      const image = document.createElement("img");
      image.src = message.content;
      image.alt = "Anonymous drawing";
      post.appendChild(image);
    } else {
      const content = document.createElement("p");

      try {
        const url = new URL(message.content);

        if (["https:", "http:"].includes(url.protocol)) {
          const link = document.createElement("a");
          link.href = url.href;
          link.textContent = url.href;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
          content.appendChild(link);
        } else {
          content.textContent = message.content;
        }
      } catch {
        content.textContent = message.content;
      }

      post.appendChild(content);
    }

    feed.appendChild(post);
  }
}

loadMessages();
