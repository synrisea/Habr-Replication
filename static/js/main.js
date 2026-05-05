document.addEventListener('DOMContentLoaded', function () {
    initMobileMenu();
    initDropdowns();
    autoHideAlerts();
});


function initMobileMenu() {
    const btn = document.getElementById('mobile-menu-btn');
    const menu = document.getElementById('navbar-menu');

    if (!btn || !menu) return;

    btn.addEventListener('click', function () {
        menu.classList.toggle('open');
        btn.classList.toggle('active');
    });

    menu.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function () {
            if (window.innerWidth <= 768) {
                if (!this.closest('.nav-dropdown') || !this.id) {
                    menu.classList.remove('open');
                    btn.classList.remove('active');
                }
            }
        });
    });
}


function initDropdowns() {
    document.querySelectorAll('.nav-dropdown > .nav-link').forEach(toggle => {
        toggle.addEventListener('click', function (e) {
            if (window.innerWidth <= 768) {
                e.preventDefault();
                this.closest('.nav-dropdown').classList.toggle('open');
            }
        });
    });

    document.addEventListener('click', function (e) {
        if (!e.target.closest('.nav-dropdown')) {
            document.querySelectorAll('.nav-dropdown').forEach(dd => {
                dd.classList.remove('open');
            });
        }
    });
}


function autoHideAlerts() {
    document.querySelectorAll('.alert').forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s, transform 0.5s';
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });
}


function initArticleActions(csrfToken) {
    initStarRating(csrfToken);
    initReactions(csrfToken);
    initBookmark(csrfToken);
}

function initStarRating(csrfToken) {
    const container = document.getElementById('star-rating');
    if (!container) return;

    const slug = container.dataset.slug;
    const stars = container.querySelectorAll('.star-btn');

    stars.forEach(star => {
        if (star.disabled) return;

        star.addEventListener('mouseenter', function () {
            const score = parseInt(this.dataset.score);
            stars.forEach(s => {
                s.classList.toggle('active', parseInt(s.dataset.score) <= score);
            });
        });

        container.addEventListener('mouseleave', function () {
            const currentScore = container.dataset.currentScore || 0;
            stars.forEach(s => {
                s.classList.toggle('active', parseInt(s.dataset.score) <= currentScore);
            });
        });

        star.addEventListener('click', function () {
            const score = this.dataset.score;

            fetch(`/article/${slug}/rate/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': csrfToken,
                },
                body: `score=${score}`,
            })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        container.dataset.currentScore = data.user_score;
                        document.getElementById('rating-value').textContent = data.average_rating;
                        document.getElementById('rating-count').textContent = `(${data.ratings_count} ratings)`;

                        stars.forEach(s => {
                            s.classList.toggle('active', parseInt(s.dataset.score) <= data.user_score);
                        });

                        container.style.transform = 'scale(1.1)';
                        setTimeout(() => container.style.transform = 'scale(1)', 200);
                    }
                })
                .catch(err => console.error('Rating error:', err));
        });
    });
}

function initReactions(csrfToken) {
    const likeBtn = document.getElementById('like-btn');
    const dislikeBtn = document.getElementById('dislike-btn');

    if (!likeBtn || !dislikeBtn) return;
    if (likeBtn.disabled) return;

    const slug = likeBtn.dataset.slug;

    function handleReaction(type) {
        fetch(`/article/${slug}/react/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': csrfToken,
            },
            body: `reaction_type=${type}`,
        })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('likes-count').textContent = data.likes_count;
                    document.getElementById('dislikes-count').textContent = data.dislikes_count;

                    likeBtn.classList.toggle('active', data.user_reaction === 'like');
                    dislikeBtn.classList.toggle('active', data.user_reaction === 'dislike');

                    const btn = type === 'like' ? likeBtn : dislikeBtn;
                    btn.style.transform = 'scale(1.15)';
                    setTimeout(() => btn.style.transform = 'scale(1)', 200);
                }
            })
            .catch(err => console.error('Reaction error:', err));
    }

    likeBtn.addEventListener('click', () => handleReaction('like'));
    dislikeBtn.addEventListener('click', () => handleReaction('dislike'));
}

function initBookmark(csrfToken) {
    const btn = document.getElementById('bookmark-btn');
    if (!btn || btn.disabled) return;

    const slug = btn.dataset.slug;

    btn.addEventListener('click', function () {
        fetch(`/article/${slug}/bookmark/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': csrfToken,
            },
            body: '',
        })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    btn.classList.toggle('active', data.is_bookmarked);
                    btn.querySelector('#bookmark-text').textContent =
                        data.is_bookmarked ? 'In Favorites' : 'To Bookmarks';
                    btn.firstChild.textContent = data.is_bookmarked ? '★ ' : '☆ ';

                    btn.style.transform = 'scale(1.1)';
                    setTimeout(() => btn.style.transform = 'scale(1)', 200);
                }
            })
            .catch(err => console.error('Bookmark error:', err));
    });
}
