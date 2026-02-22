let currentPair = null;
let comparisonsDone = 0;

const views = {
    setup: document.getElementById('setup-view'),
    compare: document.getElementById('compare-view'),
    success: document.getElementById('success-view')
};

const dom = {
    folderInput: document.getElementById('folder-path'),
    setupError: document.getElementById('setup-error'),
    imgLeft: document.getElementById('img-left'),
    imgRight: document.getElementById('img-right'),
    stats: document.getElementById('stats'),
    imgCount: document.getElementById('img-count'),
    cmpCount: document.getElementById('cmp-count'),
    loadingOverlay: document.getElementById('loading-overlay'),
    successMessage: document.getElementById('success-message')
};

function showView(viewName) {
    Object.values(views).forEach(v => v.classList.add('hidden'));
    views[viewName].classList.remove('hidden');
    views[viewName].style.animation = 'none';
    views[viewName].offsetHeight; /* trigger reflow */
    views[viewName].style.animation = null;
}

async function loadImages() {
    const path = dom.folderInput.value.trim();
    if (!path) return;

    dom.setupError.classList.add('hidden');

    try {
        const res = await fetch(`/api/images?path=${encodeURIComponent(path)}`);
        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.detail || "Error loading directory");
        }

        dom.imgCount.textContent = data.count;
        dom.cmpCount.textContent = "0";
        comparisonsDone = 0;

        dom.stats.classList.remove('hidden');
        showView('compare');

        await fetchNextPair();

    } catch (e) {
        console.error(e);
        dom.setupError.textContent = e.message;
        dom.setupError.classList.remove('hidden');
    }
}

async function fetchNextPair() {
    dom.loadingOverlay.classList.remove('hidden');

    try {
        const res = await fetch('/api/next-pair');
        if (!res.ok) throw new Error("Failed to fetch pair");

        const data = await res.json();
        currentPair = data.pair;

        const loadImageWithRetry = (imgElement, src, retries = 3) => {
            return new Promise((resolve, reject) => {
                const attemptLoad = (attemptsLeft) => {
                    imgElement.onload = resolve;
                    imgElement.onerror = () => {
                        if (attemptsLeft > 0) {
                            console.warn(`Retrying image load for ${src}, ${attemptsLeft} attempts left`);
                            setTimeout(() => attemptLoad(attemptsLeft - 1), 500);
                        } else {
                            reject(new Error(`Failed to load image: ${src}`));
                        }
                    };
                    imgElement.src = `${src}?t=${new Date().getTime()}`; // Cache buster for retries
                };
                attemptLoad(retries);
            });
        };

        await Promise.all([
            loadImageWithRetry(dom.imgLeft, `/preview/${currentPair[0].id}`),
            loadImageWithRetry(dom.imgRight, `/preview/${currentPair[1].id}`)
        ]);

    } catch (e) {
        console.error(e);
        alert("Not enough images to compare, or an error occurred.");
    } finally {
        dom.loadingOverlay.classList.add('hidden');
    }
}

async function vote(side) {
    if (!currentPair) return;

    // Force clear hover immediately and disable interactions momentarily
    document.querySelectorAll('.image-wrapper').forEach(w => w.classList.remove('is-hovered'));

    const winnerId = side === 'left' ? currentPair[0].id : currentPair[1].id;
    const loserId = side === 'left' ? currentPair[1].id : currentPair[0].id;

    currentPair = null; // block fast clicking

    try {
        await fetch('/api/vote', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ winner_id: winnerId, loser_id: loserId })
        });

        comparisonsDone++;
        dom.cmpCount.textContent = comparisonsDone;

        await fetchNextPair();

    } catch (e) {
        console.error(e);
        alert("Error submitting vote.");
    }
}

function finishSorting() {
    document.getElementById('confirm-modal').classList.remove('hidden');
}

function closeConfirmModal() {
    document.getElementById('confirm-modal').classList.add('hidden');
}

async function executeFinishSorting() {
    closeConfirmModal();

    try {
        const res = await fetch('/api/complete', { method: 'POST' });
        const data = await res.json();

        if (!res.ok) throw new Error(data.detail || "Failed to copy files");

        dom.successMessage.textContent = data.message;
        dom.stats.classList.add('hidden');
        showView('success');

    } catch (e) {
        console.error(e);
        alert("Error copying files: " + e.message);
    }
}

function resetApp() {
    dom.folderInput.value = '';
    showView('setup');
}

// Hover state management
document.querySelectorAll('.image-card').forEach(card => {
    const wrapper = card.querySelector('.image-wrapper');
    card.addEventListener('pointerenter', () => {
        wrapper.classList.add('is-hovered');
    });
    card.addEventListener('pointerleave', () => {
        wrapper.classList.remove('is-hovered');
    });
});

