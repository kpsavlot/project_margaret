const $ = id => document.getElementById(id);
let sessionId, stream, recorder, chunks, startedAt, interrupted, busy = false;

function add(text, cls) {
    const p = document.createElement('p');
    p.textContent = text;
    if (cls) p.className = cls;
    
    $("log").appendChild(p);
}

function speak(text, stopped) {
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "en-GB";
    u.rate = stopped ? 1 : 0.85;
    u.pitch = stopped ? 1.3 : 0.9;
    speechSynthesis.speak(u);
}

async function api(url, options = {}) {
  const res = await fetch(url, { method: "POST", ...options });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Something went wrong");
  return data;
}

function controls(on) {
  ["talk", "end", "help"].forEach(id => $(id).disabled = !on);
  $("start").disabled = on;
}

function show(data) {
    if (data.student_text) add("You: " + data.student_text);
    add((data.stopped ? "" : "Margaret: ") + data.reply, data.stopped ? "stopped" : "");
    speak(data.reply, data.stopped);
    if (data.stopped) controls(false);
}

$("start").onclick = async () => {
  try {
    stream = stream || await navigator.mediaDevices.getUserMedia({ audio: true });
    const data = await api("/sessions");
    sessionId = data.id;
    $("log").textContent = "";
    controls(true);
    show(data);
  } catch (e) { $("status").textContent = e.message; }
};

$("talk").onpointerdown = () => {
  if (busy) return;
  interrupted = speechSynthesis.speaking;
  speechSynthesis.cancel();
  chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = e => chunks.push(e.data);
  recorder.onstop = send;
  recorder.start();
  startedAt = Date.now();
  $("status").textContent = "Listening...";
};

const release = () => { if (recorder?.state === "recording") recorder.stop(); };
$("talk").onpointerup = $("talk").onpointerleave = $("talk").onpointercancel = release;

async function send() {
  const duration = (Date.now() - startedAt) / 1000;
  if (duration < 0.5) { $("status").textContent = "Hold the button while you speak"; return; }
  const type = recorder.mimeType;
  const form = new FormData();
  form.append("audio", new Blob(chunks, { type }), type.includes("mp4") ? "a.mp4" : "a.webm");
  form.append("duration", duration);
  form.append("interrupted", interrupted);
  busy = true;
  $("status").textContent = "Margaret is thinking...";
  try {
    show(await api(`/sessions/${sessionId}/turns/audio`, { body: form }));
    $("status").textContent = "";
  } catch (e) { $("status").textContent = e.message; }
  busy = false;
}

$("help").onclick = async () => {
  try { show(await api(`/sessions/${sessionId}/help`)); }
  catch (e) { $("status").textContent = e.message; }
};

$("end").onclick = async () => {
  speechSynthesis.cancel();
  $("status").textContent = "Preparing feedback...";
  try {
    const { feedback } = await api(`/sessions/${sessionId}/end`);
    if (feedback) {
      for (const [name, s] of Object.entries(feedback)) {
        add(`${name.toUpperCase()}. Did well: ${s.strength} Try next: ${s.improvement}`);
      }
    } else add("No feedback for this session.");
    controls(false);
    $("status").textContent = "";
  } catch (e) { $("status").textContent = e.message; }
};