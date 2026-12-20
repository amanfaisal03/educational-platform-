(() => {
    'use strict';
    const outline = document.querySelector('.course-outline');
    const lessons = [...outline.querySelectorAll('.lesson-item')];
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

    let pdfUrl;
    let pdfRequest;

    async function displayMaterial(type) {
        pdfRequest?.abort();
        if (pdfUrl) URL.revokeObjectURL(pdfUrl);
        const lesson = lessons[selected]?.dataset;
        openPdf.hidden = true;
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
            if (type !== 'pdf') return;
            pdfRequest = new AbortController();
            const { signal } = pdfRequest;
            try {
                const response = await fetch(lesson.pdf, { signal });
                if (!response.ok || !response.headers.get('content-type')?.includes('application/pdf')) {
                    throw new Error();
                }
                const file = await response.blob();
                if (signal.aborted) return;
                pdfUrl = URL.createObjectURL(file);
                pdf.src = pdfUrl;
                openPdf.href = pdfUrl;
                openPdf.hidden = false;
            } catch {
                if (signal.aborted) return;
                pdf.hidden = true;
                message.hidden = false;
                message.textContent = 'ملف PDF غير متاح لهذا الدرس أو تعذّر تحميله.';
            }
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
        if (reveal) item.open = true;
        document.getElementById('lesson-title').textContent = lesson.title ?? 'محتوى الدورة';
        document.getElementById('unit-title').textContent = lesson.unitTitle ?? '';
        previous.disabled = index <= 0;
        complete.disabled = !lesson.video && !lesson.pdf;
        complete.textContent = index === lessons.length - 1 ? 'إنهاء الدرس' : 'إنهاء الدرس والتالي';
        showVideo.hidden = !lesson.video;
        showPdf.hidden = !lesson.pdf;
        openPdf.hidden = true;
        if (material) displayMaterial(material);
        else {
            displayMaterial('');
            message.textContent = 'اختر الفيديو أو ملف PDF لعرض الدرس.';
        }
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
})();
