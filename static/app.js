const canvas     = document.getElementById('viz');
const ctx        = canvas.getContext('2d');
const statusEl   = document.getElementById('status');
const chatEl     = document.getElementById('chat');
const resetBtn   = document.getElementById('reset-btn');
const historyBtn = document.getElementById('history-btn');
const drawer     = document.getElementById('drawer');
const overlay    = document.getElementById('overlay');
const closeBtn   = document.getElementById('close-btn');

// ── State ─────────────────────────────────────────────────────────────────────
let state         = 'idle';
let mediaRecorder = null;
let audioChunks   = [];
let analyser      = null;
let audioCtx      = null;
let dataArray     = null;
let voices        = [];

// ── Canvas sizing ─────────────────────────────────────────────────────────────
function resize() {
    const avail = Math.min(window.innerWidth, window.innerHeight - 54);
    const size  = Math.floor(avail * 0.72);
    canvas.width  = size;
    canvas.height = size;
}
resize();
window.addEventListener('resize', resize);

const CX = () => canvas.width  / 2;
const CY = () => canvas.height / 2;
const R  = () => canvas.width  * 0.36;

// ── Draw helpers ──────────────────────────────────────────────────────────────
function clearCanvas() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
}

function drawGlow(r, alpha) {
    const g = ctx.createRadialGradient(CX(), CY(), r * 0.4, CX(), CY(), r * 1.6);
    g.addColorStop(0, `rgba(0, 180, 216, ${alpha})`);
    g.addColorStop(1, 'rgba(0, 180, 216, 0)');
    ctx.beginPath();
    ctx.arc(CX(), CY(), r * 1.6, 0, Math.PI * 2);
    ctx.fillStyle = g;
    ctx.fill();
}

function drawRing(r, alpha, width = 1.5) {
    ctx.beginPath();
    ctx.arc(CX(), CY(), r, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(0, 180, 216, ${alpha})`;
    ctx.lineWidth = width;
    ctx.stroke();
}

// ── Idle: slow breathing pulse ────────────────────────────────────────────────
function drawIdle(t) {
    clearCanvas();
    const r = R();
    const s = 1 + Math.sin(t * 0.0016) * 0.045;

    drawGlow(r * s, 0.08);
    drawRing(r * s * 1.22, 0.15);
    drawRing(r * s, 0.45, 2);

    ctx.beginPath();
    ctx.arc(CX(), CY(), r * 0.09 * s, 0, Math.PI * 2);
    ctx.fillStyle = `rgba(0, 180, 216, 0.55)`;
    ctx.fill();
}

// ── Recording: radial bars react to mic ──────────────────────────────────────
function drawRecording() {
    clearCanvas();
    analyser.getByteFrequencyData(dataArray);

    const cx = CX(), cy = CY(), r = R();
    const bars = 100;
    let sum = 0;

    ctx.lineCap = 'round';

    for (let i = 0; i < bars; i++) {
        const idx       = Math.floor(i * dataArray.length / bars);
        const amp       = dataArray[idx] / 255;
        sum += amp;

        const barLen = amp * r * 0.85 + 2;
        const angle  = (i / bars) * Math.PI * 2 - Math.PI / 2;
        const x1 = cx + Math.cos(angle) * r;
        const y1 = cy + Math.sin(angle) * r;
        const x2 = cx + Math.cos(angle) * (r + barLen);
        const y2 = cy + Math.sin(angle) * (r + barLen);

        const hue   = 185 + amp * 40;
        const light = 50 + amp * 25;
        ctx.strokeStyle = `hsla(${hue}, 100%, ${light}%, ${0.45 + amp * 0.55})`;
        ctx.lineWidth   = 2.5;
        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.lineTo(x2, y2);
        ctx.stroke();
    }

    const avg = sum / bars;
    const s   = 1 + avg * 0.14;

    drawGlow(r * s, 0.08 + avg * 0.2);
    drawRing(r * s, 0.45 + avg * 0.45, 2);

    ctx.beginPath();
    ctx.arc(cx, cy, r * (0.07 + avg * 0.09), 0, Math.PI * 2);
    ctx.fillStyle = `rgba(0, 180, 216, ${0.55 + avg * 0.45})`;
    ctx.fill();
}

// ── Processing: spinning arc ──────────────────────────────────────────────────
function drawProcessing(t) {
    clearCanvas();
    const r   = R();
    const rot = t * 0.0035;

    drawGlow(r, 0.07);
    drawRing(r, 0.15, 2);

    ctx.beginPath();
    ctx.arc(CX(), CY(), r, rot, rot + Math.PI * 1.4);
    ctx.strokeStyle = 'rgba(0, 180, 216, 0.9)';
    ctx.lineWidth   = 3.5;
    ctx.lineCap     = 'round';
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(CX(), CY(), r, rot + Math.PI * 1.4, rot + Math.PI * 1.85);
    ctx.strokeStyle = 'rgba(0, 180, 216, 0.2)';
    ctx.lineWidth   = 3.5;
    ctx.stroke();
}

// ── Animation loop ────────────────────────────────────────────────────────────
requestAnimationFrame(function loop(t) {
    if      (state === 'idle')       drawIdle(t);
    else if (state === 'recording')  drawRecording();
    else if (state === 'processing') drawProcessing(t);
    requestAnimationFrame(loop);
});

// ── TTS ───────────────────────────────────────────────────────────────────────
function loadVoices() {
    voices = speechSynthesis.getVoices();
    if (!voices.length)
        speechSynthesis.addEventListener('voiceschanged', () => { voices = speechSynthesis.getVoices(); }, { once: true });
}

function speak(text) {
    speechSynthesis.cancel();
    const utt   = new SpeechSynthesisUtterance(text);
    const voice = voices.find(v => v.name === 'Daniel') ||
                  voices.find(v => v.lang === 'en-GB')  ||
                  voices.find(v => v.lang.startsWith('en'));
    if (voice) utt.voice = voice;
    utt.rate = 0.92; utt.pitch = 0.95;
    speechSynthesis.speak(utt);
}

// ── Chat (inside drawer) ──────────────────────────────────────────────────────
function addMessage(role, text) {
    const wrap  = document.createElement('div');
    wrap.className = `message ${role}`;
    const label = document.createElement('div');
    label.className = 'label';
    label.textContent = role === 'user' ? 'You' : 'Brat';
    const body  = document.createElement('div');
    body.textContent = text;
    wrap.appendChild(label);
    wrap.appendChild(body);
    chatEl.appendChild(wrap);
    chatEl.scrollTop = chatEl.scrollHeight;
}

function setStatus(t) { statusEl.textContent = t; }

// ── Drawer ────────────────────────────────────────────────────────────────────
function openDrawer()  { drawer.classList.add('open');  overlay.classList.add('show'); }
function closeDrawer() { drawer.classList.remove('open'); overlay.classList.remove('show'); }

historyBtn.addEventListener('click', openDrawer);
closeBtn.addEventListener('click', closeDrawer);
overlay.addEventListener('click', closeDrawer);

// ── Recording ─────────────────────────────────────────────────────────────────
async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

        audioCtx  = new AudioContext();
        analyser  = audioCtx.createAnalyser();
        analyser.fftSize = 256;
        dataArray = new Uint8Array(analyser.frequencyBinCount);
        audioCtx.createMediaStreamSource(stream).connect(analyser);

        audioChunks   = [];
        mediaRecorder = new MediaRecorder(stream);
        mediaRecorder.ondataavailable = e => { if (e.data.size > 0) audioChunks.push(e.data); };
        mediaRecorder.onstop = async () => { stream.getTracks().forEach(t => t.stop()); audioCtx.close(); await processAudio(); };
        mediaRecorder.start();

        state = 'recording';
        setStatus('Recording… click to stop');
    } catch {
        setStatus('Microphone access denied.');
    }
}

function stopRecording() {
    if (state !== 'recording') return;
    mediaRecorder.stop();
    state = 'processing';
    setStatus('Transcribing…');
}

async function processAudio() {
    const blob = new Blob(audioChunks, { type: mediaRecorder.mimeType || 'audio/webm' });
    const form = new FormData();
    form.append('audio', blob, 'recording.webm');

    try {
        const { text } = await fetch('/api/transcribe', { method: 'POST', body: form }).then(r => r.json());

        if (!text.trim()) {
            state = 'idle';
            setStatus('No speech detected. Click to try again.');
            return;
        }

        addMessage('user', text);
        setStatus('Thinking…');

        const { reply } = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text }),
        }).then(r => r.json());

        addMessage('brat', reply);
        speak(reply);
        setStatus('Click the circle to speak');
    } catch (err) {
        console.error(err);
        setStatus('Something went wrong. Try again.');
    } finally {
        state = 'idle';
    }
}

// ── Events ────────────────────────────────────────────────────────────────────
canvas.addEventListener('click', () => {
    if      (state === 'idle')      startRecording();
    else if (state === 'recording') stopRecording();
});

resetBtn.addEventListener('click', async () => {
    speechSynthesis.cancel();
    await fetch('/api/reset', { method: 'POST' });
    chatEl.innerHTML = '';
    setStatus('Conversation reset.');
});

// ── Init ──────────────────────────────────────────────────────────────────────
loadVoices();
addMessage('brat', "Systems online. Good to see you. I'm Brat — at your service. How may I assist you?");
