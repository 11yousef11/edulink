const glide = "cubic-bezier(0.22, 1, 0.36, 1)";
const fields = "input, select, textarea";
let current = null;
let place = 0;
let saving = null;
let typing = null;
let marks = [];

function wait(time) {
    return new Promise(function (done) {
        setTimeout(done, time);
    });
}

function isOurs(url) {
    return url.origin === location.origin && !/^\/(admin|api|media|static)\//.test(url.pathname);
}

function setBusy(button, busy) {
    if (button && busy) {
        button.setAttribute("aria-busy", "true");
    } else if (button) {
        button.removeAttribute("aria-busy");
    }
}

function saveScroll() {
    history.replaceState({ place: place, top: scrollY }, "");
}

function play(item, frames, time, part) {
    if (calm.matches) {
        return;
    }
    return item.animate(frames, { duration: time, easing: glide, pseudoElement: part || null });
}

function isOnScreen(box) {
    return box.width > 0 && box.bottom > 64 && box.top < innerHeight;
}

function moveMark(old, item) {
    const from = old.getBoundingClientRect();
    const now = new DOMMatrix(getComputedStyle(old, "::before").transform);
    const to = item.getBoundingClientRect();
    const left = from.left + now.e - to.left;
    const size = from.width * now.a / to.width;
    play(item, [{ transform: "translateX(" + left + "px) scaleX(" + size + ")" }, { transform: "none" }], 340, "::before");
}

function slideMark(link) {
    const group = link.closest(".links, .segments");
    const old = group ? group.querySelector(".on") : null;
    if (!group || old === link) {
        return;
    }
    link.classList.add("on");
    if (!old) {
        play(link, [{ opacity: 0 }, { opacity: 1 }], 240, "::before");
        return;
    }
    moveMark(old, link);
    old.classList.remove("on");
    marks.push(old);
}

function keyOf(node) {
    return node.dataset ? node.dataset.key : undefined;
}

function patchField(old, fresh) {
    if (old === typing || old.type === "file" || old.type === "password" && old.closest(".step")) {
        return;
    }
    if (old.type === "checkbox" || old.type === "radio") {
        old.checked = fresh.checked;
    } else if (old.value !== fresh.value) {
        old.value = fresh.value;
    }
}

function patchChildren(old, fresh, added) {
    const known = {};
    const wanted = [...fresh.children].map(keyOf);
    for (const child of [...old.children]) {
        const key = keyOf(child);
        if (key && !wanted.includes(key)) {
            child.remove();
        } else if (key) {
            known[key] = child;
        }
    }
    let spot = old.firstChild;
    for (const child of [...fresh.childNodes]) {
        const key = keyOf(child);
        let same = key ? known[key] : null;
        while (same && spot && !keyOf(spot)) {
            const next = spot.nextSibling;
            spot.remove();
            spot = next;
        }
        if (!key && spot && !keyOf(spot) && spot.nodeName === child.nodeName) {
            same = spot;
        }
        if (!same) {
            old.insertBefore(child, spot);
            if (key) {
                added.push(child);
            }
            continue;
        }
        if (same === spot) {
            spot = spot.nextSibling;
        } else {
            old.insertBefore(same, spot);
        }
        patch(same, child, added);
    }
    while (spot) {
        const next = spot.nextSibling;
        spot.remove();
        spot = next;
    }
}

function patch(old, fresh, added) {
    if (old.nodeType !== 1) {
        if (old.data !== fresh.data) {
            old.data = fresh.data;
        }
        return;
    }
    if (old.isEqualNode(fresh) && !old.matches(fields) && !old.querySelector(fields)) {
        return;
    }
    for (const item of [...old.attributes]) {
        if (!fresh.hasAttribute(item.name)) {
            old.removeAttribute(item.name);
        }
    }
    for (const item of fresh.attributes) {
        if (old.getAttribute(item.name) !== item.value) {
            old.setAttribute(item.name, item.value);
        }
    }
    const value = old.matches(fields) ? fresh.cloneNode(true) : null;
    patchChildren(old, fresh, added);
    if (value) {
        patchField(old, value);
    }
}

function moveStep(from, height) {
    const step = document.querySelector(".step.now");
    if (!step || step === from) {
        return;
    }
    const card = step.closest(".panel");
    const move = step.previousElementSibling === from ? 24 : -24;
    play(card, [{ height: height + "px" }, { height: card.offsetHeight + "px" }], 340);
    play(step, [{ opacity: 0, transform: "translateX(" + move + "px)" }, { opacity: 1, transform: "none" }], 340);
    step.querySelector("input:not([type=radio])").focus();
}

function updateMain(old, fresh, top) {
    const boxes = {};
    const added = [];
    const items = old.querySelectorAll("[data-key]");
    for (const item of items) {
        boxes[item.dataset.key] = item.getBoundingClientRect();
    }
    for (const item of items) {
        item.getAnimations().forEach(function (move) {
            move.cancel();
        });
    }
    const step = old.querySelector(".step.now");
    const height = step ? step.closest(".panel").offsetHeight : 0;
    patch(old, fresh, added);
    scrollTo(0, top);
    moveStep(step, height);
    for (const item of old.querySelectorAll("[data-key]")) {
        const from = boxes[item.dataset.key];
        const to = item.getBoundingClientRect();
        if (added.includes(item)) {
            play(item, [{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "none" }], 320);
        } else if (from && !item.parentElement.closest("[data-key]") && (isOnScreen(from) || isOnScreen(to))) {
            const x = from.left - to.left;
            const y = from.top - to.top;
            if (x || y) {
                play(item, [{ transform: "translate(" + x + "px, " + y + "px)" }, { transform: "none" }], 380);
            }
        }
    }
}

function fly(item, from) {
    const to = item.getBoundingClientRect();
    if (!isOnScreen(to) || calm.matches) {
        return;
    }
    const copy = item.cloneNode(true);
    copy.classList.add("flying");
    copy.style.left = to.left + "px";
    copy.style.top = to.top + "px";
    copy.style.width = to.width + "px";
    copy.style.height = to.height + "px";
    document.body.append(copy);
    item.style.visibility = "hidden";
    const x = from.left - to.left;
    const y = from.top - to.top;
    const flight = play(copy, [
        { transform: "translate(" + x + "px, " + y + "px) scale(" + from.width / to.width + ", " + from.height / to.height + ")" },
        { transform: "none" }
    ], 420);
    flight.finished.finally(function () {
        copy.remove();
        item.style.visibility = "";
    });
}

function swapMain(old, fresh, way, top, link) {
    const boxes = {};
    for (const item of old.querySelectorAll("[data-morph]")) {
        const box = item.getBoundingClientRect();
        if (isOnScreen(box) && (!boxes[item.dataset.morph] || link && link.contains(item))) {
            boxes[item.dataset.morph] = box;
        }
    }
    const oldTop = old.getBoundingClientRect().top;
    old.replaceWith(fresh);
    scrollTo(0, top);
    const move = way === "back" ? -18 : 18;
    if (!calm.matches) {
        old.className = "ghost";
        old.inert = true;
        old.style.top = oldTop + "px";
        fresh.after(old);
        play(old, [{ opacity: 1 }, { opacity: 0 }], 110).finished.finally(function () {
            old.remove();
        });
    }
    for (const item of fresh.querySelectorAll("[data-morph]")) {
        const box = boxes[item.dataset.morph];
        if (box) {
            delete boxes[item.dataset.morph];
            fly(item, box);
        }
    }
    play(fresh, [{ opacity: 0, transform: "translateX(" + move + "px)" }, { opacity: 1, transform: "none" }], 340);
}

function updateHeader(fresh) {
    const header = document.querySelector("header.top");
    const links = [...header.querySelectorAll(".links a")];
    const freshLinks = [...fresh.querySelectorAll(".links a")];
    const next = freshLinks.findIndex(function (link) {
        return link.classList.contains("on");
    });
    if (next > -1 && links.length === freshLinks.length) {
        slideMark(links[next]);
    }
    patch(header, fresh, []);
}

function showPage(page, way, top, options) {
    for (const item of document.querySelectorAll(".ghost, .flying")) {
        item.remove();
    }
    const main = document.querySelector("main");
    const fresh = page.querySelector("main");
    const isPost = options.method === "POST";
    const active = document.activeElement;
    typing = !isPost && !options.fromHistory && active && active.type === "search" ? active : null;
    document.title = page.title;
    updateHeader(page.querySelector("header.top"));
    const samePage = main.dataset.page === fresh.dataset.page;
    if (samePage) {
        updateMain(main, fresh, top);
    } else {
        swapMain(main, fresh, way, top, options.link);
    }
    showPreview();
    addToasts(page.querySelector(".toasts").children);
    const wrong = document.querySelector(".invalid input, .invalid select, .invalid textarea");
    const first = samePage ? null : document.querySelector("[autofocus]");
    if (isPost && wrong) {
        wrong.focus();
    } else if (first) {
        first.focus();
    } else if (!samePage || !document.activeElement || document.activeElement === document.body) {
        document.querySelector("main").focus({ preventScroll: true });
    }
}

async function visit(url, options) {
    if (current) {
        current.abort();
    }
    current = new AbortController();
    const mine = current;
    const isPost = options.method === "POST";
    root.classList.add("loading");
    const slow = setTimeout(function () {
        setBusy(options.button, true);
    }, 150);
    const isStep = Boolean(options.button && options.button.name === "step");
    if (isPost && !isStep) {
        setBusy(options.button, true);
    }
    let answer = null;
    let text = "";
    try {
        answer = await fetch(url, { method: options.method, body: options.body, signal: mine.signal });
        text = await answer.text();
        await wait(isPost && !isStep ? 300 : 0);
    } catch (error) {
        answer = null;
    }
    clearTimeout(slow);
    if (mine !== current) {
        setBusy(options.button, false);
        return;
    }
    root.classList.remove("loading");
    current = null;
    if (!answer) {
        setBusy(options.button, false);
        marks.reverse().forEach(slideMark);
        marks = [];
        showOffline();
        return;
    }
    marks = [];
    const page = new DOMParser().parseFromString(text, "text/html");
    if (!page.querySelector("header.top")) {
        if (isPost && !answer.redirected) {
            document.open();
            document.write(text);
            document.close();
        } else {
            location.href = answer.url;
        }
        return;
    }
    let top = options.top || 0;
    if (!options.fromHistory) {
        clearTimeout(saving);
        saveScroll();
        if (new URL(answer.url).pathname === location.pathname && !options.toTop) {
            top = scrollY;
        }
        if (answer.url === location.href) {
            history.replaceState({ place: place, top: top }, "");
        } else {
            place += 1;
            history.pushState({ place: place, top: top }, "", answer.url);
        }
    } else if (answer.url !== location.href) {
        history.replaceState({ place: place, top: 0 }, "", answer.url);
    }
    showPage(page, options.way, top, options);
}

function wayTo(link) {
    if (link.dataset.way) {
        return link.dataset.way;
    }
    const tabs = [...document.querySelectorAll(".links a")];
    const now = tabs.findIndex(function (tab) {
        return tab.classList.contains("on");
    });
    const next = tabs.indexOf(link);
    return next > -1 && next < now ? "back" : "forward";
}

document.addEventListener("click", function (event) {
    const link = event.target.closest("a[href]");
    if (!link || event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
        return;
    }
    const url = new URL(link.href);
    if (link.target || link.getAttribute("href").startsWith("#") || !isOurs(url)) {
        return;
    }
    event.preventDefault();
    const form = link.closest(".filters") ? link.closest("form") : null;
    if (form) {
        url.searchParams.set("q", form.elements.q.value);
    }
    const way = wayTo(link);
    slideMark(link);
    visit(url, { way: way, link: link, button: link.closest(".btn"), toTop: Boolean(link.closest(".pages, .links")) });
});

document.addEventListener("submit", function (event) {
    const form = event.target;
    const button = event.submitter;
    const url = new URL(form.action);
    if (event.defaultPrevented || !isOurs(url)) {
        return;
    }
    event.preventDefault();
    if (form.method === "get") {
        url.search = new URLSearchParams(new FormData(form));
        visit(url, { way: "forward" });
        return;
    }
    if (button && button.getAttribute("aria-busy")) {
        return;
    }
    visit(url, { method: "POST", body: new FormData(form, button), way: "forward", button: button });
});

document.addEventListener("click", function (event) {
    if (event.detail > 1 && event.target.closest(".step-buttons")) {
        event.preventDefault();
    }
});

document.addEventListener("change", function (event) {
    const label = event.target.closest(".segments label");
    if (label) {
        moveMark(label.parentElement.querySelector("label:not(:has(input:checked))"), label);
    }
});

addEventListener("scroll", function () {
    clearTimeout(saving);
    saving = setTimeout(function () {
        if (!root.classList.contains("loading")) {
            saveScroll();
        }
    }, 120);
}, { passive: true });

addEventListener("popstate", function (event) {
    if (!event.state) {
        return;
    }
    const way = event.state.place < place ? "back" : "forward";
    place = event.state.place;
    visit(location.href, { way: way, top: event.state.top, fromHistory: true });
});

history.scrollRestoration = "manual";
if (history.state) {
    place = history.state.place;
    scrollTo(0, history.state.top);
}
saveScroll();
