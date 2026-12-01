(() => {
    'use strict';
    const outline = document.querySelector('.course-outline');
    const lessons = [...outline.querySelectorAll('.lesson-item')];
    const search = document.getElementById('outline-search');
    const video = document.getElementById('lesson-video');
    const pdf = document.getElementById('lesson-pdf');
    const play = document.getElementById('play-button');
    const message = document.getElementById('player-message');
    const previous = document.getElementById('previous-lesson');
    const complete = document.getElementById('complete-lesson');
    const showVideo = document.getElementById('show-video');
    const showPdf = document.getElementById('show-pdf');
    const openPdf = document.getElementById('open-pdf');
    const completed = new Set();
    let selected = -1;
    let mode = '';

    if (search) {
        const groups = [...outline.querySelectorAll('details')];
        const unitGroups = outline.querySelectorAll('.unit-group');
        const noResults = document.getElementById('outline-no-results');
        let openBeforeSearch;

        search.hidden = false;
        search.addEventListener('input', () => {
            const query = search.value.trim().toLocaleLowerCase();
            if (!query) {
                groups.forEach(item => { item.hidden = false; });
                openBeforeSearch?.forEach((open, group) => { group.open = open; });
                openBeforeSearch = undefined;
                noResults.hidden = true;
                return;
            }

            openBeforeSearch ??= new Map(groups.map(group => [group, group.open]));
            unitGroups.forEach(group => {
                const units = [...group.querySelectorAll('.outline-unit')];
                units.forEach(unit => {
                    const unitMatches = unit.firstElementChild.textContent.toLocaleLowerCase().includes(query);
                    const lessonGroups = [...unit.querySelectorAll('.lesson-group')];
                    lessonGroups.forEach(lessonGroup => {
                        const items = [...lessonGroup.querySelectorAll('.lesson-item')];
                        items.forEach(item => {
                            item.hidden = !unitMatches && !item.dataset.title.toLocaleLowerCase().includes(query);
                        });
                        lessonGroup.hidden = items.every(item => item.hidden);
                        lessonGroup.open = !lessonGroup.hidden;
                    });
                    unit.hidden = !unitMatches && lessonGroups.every(lessonGroup => lessonGroup.hidden);
                    unit.open = !unit.hidden;
                });
                group.hidden = units.every(unit => unit.hidden);
                group.open = !group.hidden;
            });
            noResults.hidden = [...unitGroups].some(group => !group.hidden);
        });
    }

    function displayMaterial(type) {
        const lesson = lessons[selected]?.dataset;
        mode = type;
        video.pause();
        video.hidden = type !== 'video';
        pdf.hidden = type !== 'pdf';
        play.hidden = type !== 'video';
        message.hidden = Boolean(type);
        showVideo.setAttribute('aria-pressed', String(type === 'video'));
        showPdf.setAttribute('aria-pressed', String(type === 'pdf'));
        lessons[selected]?.querySelectorAll('[data-material]').forEach(button => {
            button.setAttribute('aria-pressed', String(button.dataset.material === type));
        });
        pdf.removeAttribute('src');
        if (type === 'video') {
            video.src = lesson.video;
            video.load();
        } else {
            video.removeAttribute('src');
            video.load();
            if (type === 'pdf') pdf.src = lesson.pdf;
            else message.textContent = 'لم تُضف مواد لهذا الدرس بعد.';
        }
    }

    function selectLesson(index, reveal = true, material) {
        const item = lessons[index];
        if (!item) return;
        const previousLesson = lessons[selected];
        previousLesson?.removeAttribute('aria-current');
        previousLesson?.querySelectorAll('[data-material]').forEach(button => {
            button.setAttribute('aria-pressed', 'false');
        });
        item.setAttribute('aria-current', 'true');
        selected = index;
        const lesson = item.dataset;
        if (reveal) {
            if (item.hidden) {
                search.value = '';
                search.dispatchEvent(new Event('input'));
            }
            item.closest('.unit-group').open = true;
            item.closest('.outline-unit').open = true;
            item.closest('.lesson-group').open = true;
            item.open = true;
        }
        document.getElementById('lesson-title').textContent = lesson.title ?? 'محتوى الدورة';
        document.getElementById('unit-title').textContent = lesson.unitTitle ?? '';
        previous.disabled = index <= 0;
        complete.disabled = !lesson.video && !lesson.pdf;
        complete.textContent = index === lessons.length - 1 ? 'إنهاء الدرس' : 'إنهاء الدرس والتالي';
        showVideo.hidden = !lesson.video;
        showPdf.hidden = !lesson.pdf;
        openPdf.hidden = !lesson.pdf;
        if (lesson.pdf) openPdf.href = lesson.pdf;
        else openPdf.removeAttribute('href');
        displayMaterial(material ?? (lesson.video ? 'video' : (lesson.pdf ? 'pdf' : '')));
    }

    lessons.forEach((lesson, index) => {
        const materials = lesson.querySelectorAll('[data-material]');
        if (!materials.length) {
            lesson.firstElementChild.addEventListener('click', () => {
                if (!lesson.open && selected !== index) selectLesson(index, false);
            });
        }
        materials.forEach(button => {
            button.addEventListener('click', () => {
                if (selected === index) displayMaterial(button.dataset.material);
                else selectLesson(index, true, button.dataset.material);
            });
        });
    });
    showVideo.addEventListener('click', () => displayMaterial('video'));
    showPdf.addEventListener('click', () => displayMaterial('pdf'));
    play.addEventListener('click', () => {
        video.play().catch(() => {
            message.textContent = 'تعذّر تشغيل الفيديو. حاول تشغيله من عناصر التحكم أو اختر الدرس مجدداً.';
            message.hidden = false;
            play.hidden = true;
        });
    });
    video.addEventListener('play', () => { play.hidden = true; message.hidden = true; });
    video.addEventListener('error', () => {
        if (mode !== 'video' || !video.getAttribute('src')) return;
        play.hidden = true;
        message.textContent = 'تعذّر تحميل الفيديو. تحقق من اتصالك ومن اشتراكك في الدورة ثم حاول مجدداً.';
        message.hidden = false;
    });
    previous.addEventListener('click', () => selectLesson(selected - 1));
    complete.addEventListener('click', () => {
        if (selected < 0) return;
        const lesson = lessons[selected];
        const status = lesson.querySelector('.lesson-progress');
        status.textContent = '100%';
        status.setAttribute('aria-label', 'مكتمل');
        completed.add(lesson.dataset.lessonId);
        const percent = Math.round(completed.size / lessons.length * 100);
        document.getElementById('course-progress').value = percent;
        document.getElementById('progress-label').textContent = `${percent}% مكتمل`;
        if (selected < lessons.length - 1) selectLesson(selected + 1);
        else { complete.textContent = 'تم إنهاء الدرس ✓'; complete.disabled = true; }
    });
    const initialUnit = outline.dataset.initialUnit;
    const initialIndex = initialUnit
        ? lessons.findIndex(lesson => lesson.dataset.unitId === initialUnit)
        : 0;
    selectLesson(initialIndex, Boolean(initialUnit));
})();
