// Shows what a term means, on hover, on focus and on the first tap. Without it, the link goes to the Terms page.
(() => {
    const box = document.createElement('div');
    box.className = 'definition';
    box.id = 'definition';
    box.setAttribute('role', 'tooltip');
    box.hidden = true;
    // Not a stop for the Tab key: it would come at the end of the page, and Enter on the term goes to the same page.
    box.innerHTML = '<b></b><span></span><a tabindex="-1">All terms</a>';
    document.body.append(box);
    const [name, text, all] = box.children;
    // A click on the link must not take the focus from the term first, because that hides the box.
    all.addEventListener('mousedown', (event) => event.preventDefault());

    let shown = null;
    let timer;
    const termAt = (event) => event.target.closest?.('a.term');

    const hide = () => {
        clearTimeout(timer);
        shown?.removeAttribute('aria-describedby');
        shown = null;
        box.hidden = true;
    };

    const show = (term) => {
        hide();
        shown = term;
        name.textContent = term.dataset.term;
        text.textContent = term.dataset.says;
        all.href = term.href.replace(/#.*/, '#terms');
        term.setAttribute('aria-describedby', box.id);
        box.hidden = false;
        // Below the word, or above it where there is more room, and never past the sides of the window.
        const word = term.getBoundingClientRect();
        const { clientWidth, clientHeight } = document.documentElement;
        const gap = 6;
        const below = clientHeight - word.bottom;
        const isAbove = below < box.offsetHeight + gap && word.top > below;
        const left = Math.max(8, Math.min(word.left, clientWidth - box.offsetWidth - 8));
        box.style.left = `${left + scrollX}px`;
        box.style.top = `${(isAbove ? word.top - box.offsetHeight - gap : word.bottom + gap) + scrollY}px`;
    };

    // The delays let the pointer pass over a term, and move from the term to its definition.
    document.addEventListener('pointerover', (event) => {
        if (event.pointerType !== 'mouse') return;
        const term = termAt(event);
        clearTimeout(timer);
        if (term && term !== shown) timer = setTimeout(show, 300, term);
        else if (shown && !term && shown !== document.activeElement && !box.contains(event.target)) timer = setTimeout(hide, 250);
    });
    document.addEventListener('focusin', (event) => {
        const term = termAt(event);
        if (term?.matches(':focus-visible')) show(term);
    });
    document.addEventListener('focusout', (event) => {
        if (termAt(event) === shown) hide();
    });
    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') hide();
    });

    let isTouch = false;
    document.addEventListener('pointerdown', (event) => {
        isTouch = event.pointerType !== 'mouse';
        if (shown && termAt(event) !== shown && !box.contains(event.target)) hide();
    });
    // The next tap on the same term follows the link.
    document.addEventListener('click', (event) => {
        const term = termAt(event);
        if (!isTouch || !term || term === shown) return;
        event.preventDefault();
        show(term);
    });
})();
