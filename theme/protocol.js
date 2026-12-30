// Remembers the choice between the views, keeps the reader's place when it changes, and opens what is folded for printing.
// The page works without it.
(() => {
    const choices = [...document.querySelectorAll('.view input')];
    const key = 'skylight-protocol-view';
    const choose = (value) => {
        for (const choice of choices) choice.checked = choice.value === value;
    };

    // The part of an entry that the reader looks at: the one at a line a third down the window, or the last before it.
    const partInView = () => {
        const line = innerHeight / 3;
        const parts = document.querySelectorAll('main h1, main h2, .chips, .msg, .errors, .rules, .fold, .apps, .our-server');
        return [...parts].findLast((part) => part.getBoundingClientRect().top <= line);
    };

    // The two views differ in height. By the time of the event the page has changed, so go back for a moment to measure.
    const change = (value) => {
        const root = document.documentElement;
        root.style.overflowAnchor = 'none';
        choose(value === 'rust' ? 'bytes' : 'rust');
        const part = partInView();
        const before = part?.getBoundingClientRect();
        choose(value);
        if (part) {
            const after = part.getBoundingClientRect();
            const edge = 60; // Just below mdBook's menu bar.
            let distance = after.top - before.top;
            // A part that is much shorter now would be above the window: show its start.
            if (after.bottom - distance < innerHeight / 3 && before.top < edge) distance = after.top - edge;
            scrollBy({ top: distance, behavior: 'instant' });
        }
        requestAnimationFrame(() => { root.style.overflowAnchor = ''; });
    };

    let saved;
    try { saved = localStorage.getItem(key); } catch { /* No storage: the choice lasts as long as the page. */ }
    if (choices.some((choice) => choice.value === saved)) choose(saved);
    for (const choice of choices) {
        choice.addEventListener('change', () => {
            change(choice.value);
            try { localStorage.setItem(key, choice.value); } catch { /* As above. */ }
        });
        // The arrow keys move between the choices. mdBook would turn the page.
        choice.addEventListener('keydown', (event) => {
            if (event.key.startsWith('Arrow')) event.stopPropagation();
        });
    }

    let opened = [];
    addEventListener('beforeprint', () => {
        opened = [...document.querySelectorAll('.fold:not([open]), .seen:not([open]), .group:not([open])')];
        for (const fold of opened) fold.open = true;
    });
    addEventListener('afterprint', () => {
        for (const fold of opened) fold.open = false;
    });
})();
