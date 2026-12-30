// The page with every name: a link with a name in it goes on to where the book explains that. Without this the reader follows the
// link in the list. A name that is not there shows the list.
(() => {
    // The page for printing has the list too, among everything else, and stays where it is.
    if (!/\/find(\.html)?$/.test(location.pathname)) return;
    const go = () => {
        const link = [...document.querySelectorAll('.find li')].find((item) => `#${item.id}` === location.hash)?.querySelector('a');
        // In place of this page, so that the way back does not come here again.
        if (link) location.replace(link.href);
    };
    go();
    addEventListener('hashchange', go);
})();
