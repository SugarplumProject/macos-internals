// Makes the choices of a quiz buttons, and says for each whether it is right and why. A question of an exam has one try, and
// the end of the exam gets a box with the result. Nothing is stored or sent.
(() => {
    const exam = [...document.querySelectorAll('.quiz[data-chapter]')];
    const answers = new Map(); // For each question of the exam that is answered, whether the answer was right.
    const score = document.createElement('div');
    score.className = 'msg score';
    score.setAttribute('aria-live', 'polite');
    exam.at(-1)?.after(score);

    const count = () => {
        score.innerHTML = '<p class="head">Your result</p><p></p>';
        const said = score.lastChild;
        const wrong = exam.filter((quiz) => answers.get(quiz) === false);
        if (answers.size < exam.length) {
            said.textContent = `${answers.size} of ${exam.length} answered`;
        } else if (!wrong.length) {
            said.textContent = `You got all ${exam.length} right.`;
        } else {
            said.textContent = `You got ${exam.length - wrong.length} of ${exam.length} right.`;
            const again = document.createElement('p');
            again.textContent = 'Worth another look:';
            const list = document.createElement('ul');
            // Each chapter once, in the order of the book.
            const links = new Map(wrong.map((quiz) => [Number(quiz.dataset.chapter), quiz.querySelector('.chapter a')]));
            for (const place of [...links.keys()].sort((a, b) => a - b)) {
                const item = document.createElement('li');
                item.append(links.get(place).cloneNode(true));
                list.append(item);
            }
            score.append(again, list);
        }
    };
    const answered = (quiz, isRight) => {
        if (answers.has(quiz)) return;
        answers.set(quiz, isRight);
        count();
    };
    if (exam.length) count();

    for (const quiz of document.querySelectorAll('.quiz')) {
        const answer = quiz.querySelector('details');
        const result = document.createElement('p');
        result.className = 'result';
        result.setAttribute('aria-live', 'polite');
        answer.before(result);
        const choices = [...quiz.querySelectorAll('li')];
        const right = choices.find((choice) => 'right' in choice.dataset);
        const isExam = exam.includes(quiz);

        const mark = (choice, verdict, symbol) => {
            const button = choice.firstChild;
            if (button.className) return;
            button.className = `is-${verdict}`;
            const shown = document.createElement('span');
            shown.setAttribute('role', 'img');
            shown.setAttribute('aria-label', verdict);
            shown.textContent = symbol;
            button.append(shown);
        };
        // The buttons stay reachable, so that the keyboard keeps its place.
        const settle = () => {
            mark(right, 'right', '✓');
            for (const choice of choices) choice.firstChild.setAttribute('aria-disabled', 'true');
        };

        for (const choice of choices) {
            const button = document.createElement('button');
            button.type = 'button';
            const text = document.createElement('span');
            text.append(...choice.childNodes);
            button.append(text);
            choice.append(button);
            button.addEventListener('click', () => {
                if (button.hasAttribute('aria-disabled')) return;
                const isRight = choice === right;
                if (!isRight) mark(choice, 'wrong', '✗');
                if (isRight || isExam) {
                    settle();
                    answer.hidden = true;
                }
                result.innerHTML = `<b>${isRight ? '✓ Right.' : '✗ Wrong.'}</b> ${choice.dataset.why}`;
                if (!isExam) return;
                if (!isRight) result.innerHTML += `<br><b>✓ The right answer:</b> ${right.dataset.why}`;
                result.after(answer.querySelector('.chapter'));
                answered(quiz, isRight);
            });
        }
        answer.addEventListener('toggle', () => {
            if (!answer.open) return;
            result.textContent = '';
            settle();
            if (isExam) answered(quiz, false);
        });
    }
})();
