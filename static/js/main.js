// ============================================================
// STATE
// ============================================================
const state = {
    sessionId: null,
    activeGenerationId: null,
    iterationCount: 0,
    isLocked: false,
    isLoading: false
};

// ============================================================
// API CALLS
// ============================================================

async function initSession() {
    const response = await fetch('/api/session', {
        method: 'POST',
        credentials: 'include'
    });
    const data = await response.text();
    state.sessionId = data.trim();
}

async function fetchGenerations() {
    const response = await fetch('/api/session/generations', {
        method: 'GET',
        credentials: 'include'
    });
    return await response.json();
}

async function fetchGeneration(generationId) {
    
    const response = await fetch(`/api/generation/${generationId}`, {
        method: 'GET',
        credentials: 'include'
    });
    return await response.json();
}

async function createGeneration() {
    const response = await fetch('/api/generation', {
        method: 'POST',
        credentials: 'include'
    });
    const data = await response.text();
    return parseInt(data.trim());
}

async function createIteration(generationId, prompt) {
    const response = await fetch(`/api/generation/${generationId}/iterate`, {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt })
    });
    return await response.json();
}

async function createSculpture(generationId, iterationId) {
    const response = await fetch(`/api/generation/${generationId}/sculpture`, {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ iteration_id: iterationId })
    });
    return await response.json();
}

async function toggleFavorite(generationId) {
    const response = await fetch(`/api/generation/${generationId}/favorite`, {
        method: 'PATCH',
        credentials: 'include'
    });
    return await response.json();
}

async function deleteGeneration(generationId) {
    await fetch(`/api/generation/${generationId}`, {
        method: 'DELETE',
        credentials: 'include'
    });
}

// ============================================================
// UI RENDERING
// ============================================================

function renderSidebar(generations) {
    const list = document.getElementById('conversations-list');
    list.innerHTML = '';

    generations.forEach(gen => {
        const item = document.createElement('div');
        item.className = 'convo-item' +
            (gen.generation_id === state.activeGenerationId ? ' active' : '') +
            (gen.is_favorite ? ' favorited' : '');
        item.dataset.id = gen.generation_id;
        item.innerHTML = `
            <span class="convo-name">${gen.name}</span>
            <span class="convo-favorite">★</span>
        `;
        list.appendChild(item);
    });
}

function renderIterations(iterations) {
    const chatArea = document.getElementById('chat-area');
    chatArea.innerHTML = '';
    iterations.forEach(iter => renderIterationCard(iter));
}

function renderIterationCard(iter) {
    const chatArea = document.getElementById('chat-area');
    const card = document.createElement('div');
    card.className = 'iteration-card';
    card.dataset.iterationId = iter.iteration_id;
    card.innerHTML = `
        <div class="iteration-prompt">"${iter.prompt}"</div>
        <img class="iteration-image" src="/static/uploads/${getFilename(iter.image_url)}" alt="Generated concept" />
        <div class="iteration-label">Iteration ${iter.iteration_order} of 3</div>
    `;
    chatArea.appendChild(card);
    card.scrollIntoView({ behavior: 'smooth', block: 'end' });
}

function setSpinner(visible, label = 'Generating...') {
    const spinner = document.getElementById('spinner');
    document.getElementById('spinner-label').textContent = label;
    spinner.style.display = visible ? 'flex' : 'none';
}

function updateIterationCounter(count) {
    const counter = document.getElementById('iteration-counter');
    counter.style.display = 'block';
    document.getElementById('iteration-count').textContent = count;

    const generateBtn = document.getElementById('generate-btn');
    const promptInput = document.getElementById('prompt-input');

    if (count >= 3 || state.isLocked) {
        generateBtn.disabled = true;
        promptInput.disabled = true;
        promptInput.placeholder = state.isLocked
            ? 'Sculpture finalized — start a new conversation to continue.'
            : 'Image limit reached — convert to 3D or start a new conversation.';
    }
}

function renderSculptureViewer(sculptureUrl, stlUrl) {
    if (!glbPath || !stlPath) return;
    const viewerArea = document.getElementById('viewer-area');
    const container = document.getElementById('model-viewer-container');
    const glbFilename = getFilename(sculptureUrl);

    container.innerHTML = `
        <model-viewer
            src="/static/uploads/${glbFilename}"
            alt="Generated 3D sculpture"
            auto-rotate
            camera-controls
            disable-zoom
            style="width:100%; height:100%; background:var(--bg-3); border-radius:var(--radius);"
        ></model-viewer>
    `;

    const glbBtn = document.getElementById('download-glb');
    const stlBtn = document.getElementById('download-stl');

    glbBtn.onclick = () => {
        const a = document.createElement('a');
        a.href = `/static/uploads/${glbFilename}`;
        a.download = 'sculpture.glb';
        a.click();
        glbBtn.textContent = 'Downloaded ✓';
        setTimeout(() => glbBtn.textContent = 'Download GLB', 2000);
    };

    stlBtn.onclick = () => {
        const a = document.createElement('a');
        a.href = `/static/uploads/${getFilename(stlUrl)}`;
        a.download = 'sculpture.stl';
        a.click();
        stlBtn.textContent = 'Downloaded ✓';
        setTimeout(() => stlBtn.textContent = 'Download STL', 2000);
    };

    viewerArea.style.opacity = '0';
    viewerArea.style.display = 'flex';
    viewerArea.style.transition = 'opacity 0.4s ease';
    setTimeout(() => viewerArea.style.opacity = '1', 10);
    
}

function showError(message) {
    let errorEl = document.getElementById('error-msg');
    if (!errorEl) {
        errorEl = document.createElement('p');
        errorEl.id = 'error-msg';
        errorEl.style.cssText = 'color:var(--danger);font-size:0.8rem;padding:4px 0;';
        document.getElementById('input-area').prepend(errorEl);
    }
    errorEl.textContent = message;
    setTimeout(() => errorEl.remove(), 4000);
}

function playDoneSound() {
    try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.frequency.setValueAtTime(520, ctx.currentTime);
        osc.frequency.setValueAtTime(680, ctx.currentTime + 0.1);
        gain.gain.setValueAtTime(0.15, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.4);
        osc.start(ctx.currentTime);
        osc.stop(ctx.currentTime + 0.4);
    } catch (e) {}
}

function resetToEmptyState() {
    state.activeGenerationId = null;
    state.iterationCount = 0;
    state.isLocked = false;

    document.getElementById('empty-state').style.display = 'flex';
    document.getElementById('chat-area').style.display = 'none';
    document.getElementById('chat-area').innerHTML = '';
    document.getElementById('viewer-area').style.display = 'none';
    document.getElementById('action-buttons').style.display = 'none';
    document.getElementById('iteration-counter').style.display = 'none';
    document.getElementById('generate-btn').disabled = false;
    document.getElementById('prompt-input').disabled = false;
    document.getElementById('prompt-input').placeholder = 'Describe your sculpture...';

    document.querySelectorAll('.convo-item').forEach(i => i.classList.remove('active'));
    document.getElementById('new-conversation').classList.add('active');
}

function getFilename(fullPath) {
    return fullPath.split(/[\\/]/).pop();
}

// ============================================================
// CORE ACTIONS
// ============================================================

async function loadGeneration(generationId) {
    state.activeGenerationId = parseInt(generationId);
    state.iterationCount = 0;
    state.isLocked = false;

    // Reset everything
    document.getElementById('empty-state').style.display = 'none';
    document.getElementById('viewer-area').style.display = 'none';
    document.getElementById('viewer-area').style.opacity = '0';
    document.getElementById('action-buttons').style.display = 'none';
    document.getElementById('iteration-counter').style.display = 'none';
    document.getElementById('chat-area').innerHTML = '';
    document.getElementById('chat-area').style.display = 'flex';
    document.getElementById('generate-btn').disabled = false;
    document.getElementById('prompt-input').disabled = false;
    document.getElementById('prompt-input').placeholder = 'Describe your sculpture...';

    const data = await fetchGeneration(generationId);

    renderIterations(data.iterations);
    state.iterationCount = data.iterations.length;

    if (data.iterations.length > 0) {
        updateIterationCounter(state.iterationCount);
    }

    if (data.iterations.length > 0 && !data.sculpture_url) {
        document.getElementById('action-buttons').style.display = 'flex';
    }

    if (data.sculpture_url) {
        state.isLocked = true;
        document.getElementById('action-buttons').style.display = 'none';
        renderSculptureViewer(data.sculpture_url, data.stl_url);
        updateIterationCounter(state.iterationCount);
    }
}

async function handleGenerate() {
    const promptInput = document.getElementById('prompt-input');
    const prompt = promptInput.value.trim();

    if (!prompt) { showError('Please enter a prompt.'); return; }
    if (state.isLoading) return;

    state.isLoading = true;
    document.getElementById('generate-btn').disabled = true;
    setSpinner(true, 'Generating image...');

    try {
        if (!state.activeGenerationId) {
            state.activeGenerationId = await createGeneration();
            document.getElementById('empty-state').style.display = 'none';
            document.getElementById('chat-area').style.display = 'flex';
        }

        const result = await createIteration(state.activeGenerationId, prompt);

        if (result) {
            renderIterationCard(result);
            state.iterationCount++;
            updateIterationCounter(state.iterationCount);
            document.getElementById('action-buttons').style.display = 'flex';

            if (state.iterationCount === 1) {
                const gens = await fetchGenerations();
                renderSidebar(gens);
                // highlight the new active item
                document.querySelectorAll('.convo-item').forEach(item => {
                    item.classList.toggle('active', parseInt(item.dataset.id) === state.activeGenerationId);
                });
            }

            playDoneSound();
            promptInput.value = '';
        }
    } finally {
        state.isLoading = false;
        setSpinner(false);
        if (state.iterationCount < 3 && !state.isLocked) {
            document.getElementById('generate-btn').disabled = false;
        }
    }
}

async function handleConvert() {
    if (!state.activeGenerationId) return;

    const cards = document.querySelectorAll('.iteration-card');
    if (!cards.length) return;
    const lastCard = cards[cards.length - 1];
    const iterationId = lastCard.dataset.iterationId;

    setSpinner(true, 'Converting to 3D sculpture...');
    document.getElementById('convert-btn').disabled = true;

    try {
        const result = await createSculpture(state.activeGenerationId, iterationId);

        if (result) {
            state.isLocked = true;
            document.getElementById('action-buttons').style.display = 'none';
            renderSculptureViewer(result.sculpture_url, result.stl_url);
            updateIterationCounter(state.iterationCount);
            playDoneSound();
        }
    } finally {
        setSpinner(false);
        if (!state.isLocked) {
            document.getElementById('convert-btn').disabled = false;
        }
    }
}

// ============================================================
// EVENT LISTENERS
// ============================================================

document.getElementById('theme-toggle').addEventListener('click', () => {
    const html = document.documentElement;
    const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    document.getElementById('theme-toggle').textContent = next === 'dark' ? '☀' : '☽';
    localStorage.setItem('theme', next);
});

document.getElementById('new-conversation').addEventListener('click', () => {
    resetToEmptyState();
});

document.getElementById('generate-btn').addEventListener('click', handleGenerate);

document.getElementById('prompt-input').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.ctrlKey) {
        e.preventDefault();
        handleGenerate();
    }
});

document.getElementById('prompt-input').addEventListener('input', function () {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 120) + 'px';
});

document.getElementById('convert-btn').addEventListener('click', handleConvert);

document.getElementById('conversations-list').addEventListener('click', async (e) => {
    const item = e.target.closest('.convo-item');
    if (!item) return;

    if (e.target.classList.contains('convo-favorite')) {
        e.stopPropagation();
        const id = parseInt(item.dataset.id);
        await toggleFavorite(id);
        item.classList.toggle('favorited');
        return;
    }

    const id = parseInt(item.dataset.id);
    if (id !== state.activeGenerationId) {
        await loadGeneration(id);
        // Update sidebar highlights after loading
        document.querySelectorAll('.convo-item').forEach(i => {
            i.classList.toggle('active', parseInt(i.dataset.id) === state.activeGenerationId);
        });
        document.getElementById('new-conversation').classList.remove('active');
    }
});

document.getElementById('conversations-list').addEventListener('contextmenu', async (e) => {
    e.preventDefault();
    const item = e.target.closest('.convo-item');
    if (!item) return;

    const id = parseInt(item.dataset.id);
    const name = item.querySelector('.convo-name').textContent;

    if (!confirm(`Delete "${name}"?`)) return;

    await deleteGeneration(id);

    if (state.activeGenerationId === id) {
        resetToEmptyState();
    }

    const gens = await fetchGenerations();
    renderSidebar(gens);
});

// ============================================================
// INIT
// ============================================================

async function init() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    document.getElementById('theme-toggle').textContent = savedTheme === 'dark' ? '☀' : '☽';

    await initSession();

    const generations = await fetchGenerations();

    if (generations.length > 0) {
        await loadGeneration(generations[0].generation_id);
    }

    // Render sidebar AFTER loadGeneration so activeGenerationId is set correctly
    renderSidebar(generations);
}

init();