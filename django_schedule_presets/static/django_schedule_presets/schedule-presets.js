(() => {
    function setup(root) {
        const input = root.querySelector('input[type=text]');
        if (input.disabled || input.readOnly) return;

        const row = root.querySelector('.schedule-presets-row');
        const repeat = row.querySelector('[data-repeat]');
        const day = row.querySelector('[data-day]');
        const clock = row.querySelector('input[type=time]');
        const advanced = row.querySelector('button');
        const panel = root.querySelector('.schedule-presets-advanced');

        // Cron day-of-month steps reset each month. Count elapsed hours so
        // the same interval works through February and across year boundaries.
        const custom = repeat.querySelector('[value=custom]');
        for (let weeks = 2; weeks <= 12; weeks++) {
            repeat.add(new Option(`Every ${weeks} weeks`, `${weeks * 168}h`), custom);
        }

        function expand(open) {
            panel.hidden = !open;
            advanced.setAttribute('aria-expanded', open);
        }
        advanced.addEventListener('click', () => {
            expand(panel.hidden);
            if (panel.hidden) sync();
            else input.focus();
        });
        // Native validation must be able to focus the submitted Django field.
        input.addEventListener('invalid', () => expand(true));

        function choose() {
            let value = repeat.value;
            if (value === 'custom') {
                day.hidden = true;
                clock.parentElement.hidden = true;
                expand(true);
                input.focus();
                input.select();
                return;
            }
            if (value === 'daily' || value === 'weekly') {
                const weekday = value === 'daily' ? '*' : day.value;
                const [hour, minute] = clock.value.split(':').map(Number);
                if (hour || minute || (weekday !== '*' && weekday !== '0')) {
                    value = `${minute} ${hour} * * ${weekday}`;
                }
            }
            input.value = value;
            input.dispatchEvent(new Event('input', {bubbles: true}));
            input.dispatchEvent(new Event('change', {bubbles: true}));
        }

        function sync() {
            // Only reflect patterns these controls can reproduce. Keep the
            // original expression intact during typing and on form redisplay.
            const value = input.value.trim();
            const alias = value.toLowerCase();
            const match = value.match(/^([0-5]?\d)\s+([01]?\d|2[0-3])\s+\*\s+\*\s+([*0-7])$/);
            const daily = match?.[3] === '*' || alias === 'daily' || alias === 'day';
            const weekly = (match && !daily) || alias === 'weekly' || alias === 'week';
            const hourly = value === '0 * * * *' || alias === 'hourly' || alias === 'hour';
            repeat.value = daily ? 'daily' : weekly ? 'weekly' : hourly ? 'hourly' : value;
            if (repeat.selectedIndex < 0) repeat.value = 'custom';
            day.hidden = !weekly;
            day.value = weekly && match && match[3] !== '7' ? match[3] : '0';
            clock.parentElement.hidden = !daily && !weekly;
            const time = match ? `${match[2].padStart(2, '0')}:${match[1].padStart(2, '0')}` : '00:00';
            if (clock.value !== time) clock.value = time;

            if (match) {
                input.dataset.scheduleSummary = `${daily ? 'Every day' : day.selectedOptions[0].text} at ${time}`;
            } else if (repeat.value.endsWith('h')) {
                input.dataset.scheduleSummary = repeat.selectedOptions[0].text;
            } else {
                delete input.dataset.scheduleSummary;
            }
        }
        function restore() {
            sync();
            expand(repeat.value === 'custom' || input.getAttribute('aria-invalid') === 'true');
        }
        repeat.addEventListener('change', choose);
        day.addEventListener('change', choose);
        clock.addEventListener('input', () => {
            if (clock.value) choose();
        });
        clock.addEventListener('blur', sync);
        input.addEventListener('input', sync);
        input.addEventListener('change', sync);
        input.form?.addEventListener('reset', () => requestAnimationFrame(restore));
        restore();
        row.hidden = false;
    }
    document.querySelectorAll('.schedule-presets').forEach(setup);
})();
