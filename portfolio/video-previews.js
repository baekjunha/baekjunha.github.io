(() => {
    const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
    const previews = [...document.querySelectorAll('video[data-preview]')];
    const states = new Map();

    function load(video) {
        if (video.dataset.loaded) return;
        video.querySelectorAll('source[data-src]').forEach(source => {
            source.src = source.dataset.src;
        });
        video.dataset.loaded = 'true';
        video.load();
    }

    function update(video) {
        const state = states.get(video);
        if (!state.visible || document.hidden) {
            video.pause();
        } else if (!reducedMotion.matches && !state.userPaused) {
            video.play().catch(() => {}); // Native controls remain available if autoplay is denied.
        }
    }

    previews.forEach(video => {
        const state = { visible: false, userPaused: false };
        states.set(video, state);
        video.muted = true;
        video.addEventListener('pause', () => {
            if (state.visible && !document.hidden) state.userPaused = true;
        });
        video.addEventListener('play', () => { state.userPaused = false; });
    });

    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver(entries => {
            entries.forEach(({ target: video, isIntersecting }) => {
                states.get(video).visible = isIntersecting;
                if (isIntersecting) load(video);
                update(video);
            });
        }, { threshold: 0.01 });
        previews.forEach(video => observer.observe(video));
    } else {
        // Older browsers can use the native controls without downloading every clip upfront.
        previews.forEach(load);
    }

    document.addEventListener('visibilitychange', () => previews.forEach(update));
    reducedMotion.addEventListener('change', () => {
        previews.forEach(video => {
            if (reducedMotion.matches) video.pause();
            else update(video);
        });
    });
})();
