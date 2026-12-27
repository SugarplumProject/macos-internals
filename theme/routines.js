// The filter of the list of all routines. Without it, the whole list is there.
(() => {
    const finder = document.querySelector('.finder');
    if (!finder) return;
    const field = finder.querySelector('[type=search]');
    const choices = [...finder.querySelectorAll('[type=radio]')];
    const result = finder.querySelector('output');
    const sections = [...document.querySelectorAll('.routines')].map((section) => ({
        section,
        rows: [...section.querySelectorAll('li')].map((row) => ({
            row,
            text: `${row.querySelector('.number').textContent} ${row.querySelector('.name').textContent}`.toLowerCase(),
            kind: 'documented' in row.dataset ? 'documented' : 'other',
        })),
    }));

    const filter = () => {
        const wanted = field.value.trim().toLowerCase();
        const kind = choices.find((choice) => choice.checked).value;
        let total = 0;
        for (const { section, rows } of sections) {
            let shown = 0;
            for (const each of rows) {
                const isShown = (kind === 'all' || kind === each.kind) && each.text.includes(wanted);
                each.row.hidden = !isShown;
                shown += isShown;
            }
            section.hidden = !shown;
            total += shown;
        }
        result.textContent = total === 1 ? '1 routine' : `${total} routines`;
    };
    const clear = () => {
        field.value = '';
        choices[0].checked = true;
        filter();
    };
    // A link to a row that is filtered out shows it.
    const reveal = () => {
        const target = document.getElementById(location.hash.slice(1));
        if (!target?.closest('.routines [hidden], .routines[hidden]')) return;
        clear();
        target.scrollIntoView();
    };

    finder.hidden = false;
    finder.addEventListener('input', filter);
    // mdBook would open its search, or turn the page.
    finder.addEventListener('keydown', (event) => {
        event.stopPropagation();
        if (event.key === 'Escape') clear();
    });
    filter(); // The browser may have kept what was in the field.
    reveal();
    addEventListener('hashchange', reveal);
    // The same link again changes nothing in the address.
    addEventListener('click', (event) => {
        if (event.target.closest?.('a')?.href === location.href) reveal();
    });
})();
