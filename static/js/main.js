const root = document.documentElement;
const calm = matchMedia("(prefers-reduced-motion: reduce)");
let waiting = null;
let turn = null;

function saveTheme(theme) {
    root.dataset.theme = theme;
    document.cookie = "theme=" + theme + "; path=/; max-age=31536000; samesite=lax";
    localStorage.setItem("theme", theme);
}

function switchTheme(button) {
    const theme = root.dataset.theme === "dark" ? "light" : "dark";
    if (!document.startViewTransition || calm.matches) {
        saveTheme(theme);
        return;
    }
    const box = button.getBoundingClientRect();
    root.style.setProperty("--x", box.left + box.width / 2 + "px");
    root.style.setProperty("--y", box.top + box.height / 2 + "px");
    root.classList.add("turning");
    turn = document.startViewTransition(function () {
        saveTheme(theme);
    });
    turn.finished.finally(function () {
        root.classList.remove("turning");
        turn = null;
    });
}

function closeToast(toast) {
    toast.classList.add("leaving");
    setTimeout(function () {
        toast.remove();
    }, calm.matches ? 0 : 260);
}

function showOffline() {
    addToasts([document.getElementById("offline").content.firstElementChild.cloneNode(true)]);
}

function addToasts(toasts) {
    const list = document.querySelector(".toasts");
    if (toasts.length) {
        [...list.children].forEach(closeToast);
        list.append(...toasts);
    }
}

function showPreview() {
    const input = document.querySelector("[name=cover]");
    if (input && input.files[0]) {
        document.querySelector(".drop img").src = URL.createObjectURL(input.files[0]);
    }
}

document.addEventListener("pointerdown", function () {
    if (turn) {
        turn.skipTransition();
    }
}, true);

document.addEventListener("click", function (event) {
    if (event.target === root) {
        const item = document.elementFromPoint(event.clientX, event.clientY).closest("a, button, label, input, select, textarea");
        if (item) {
            item.focus();
            item.click();
        }
        return;
    }
    const button = event.target.closest("button");
    if (!button) {
        return;
    }
    if (button.classList.contains("theme")) {
        switchTheme(button);
    }
    if (button.closest(".toast")) {
        closeToast(button.closest(".toast"));
    }
    if (button.closest("#confirm")) {
        button.closest("#confirm").close();
        if (button.value === "yes") {
            waiting.dataset.sure = "yes";
            waiting.requestSubmit(waiting.querySelector("[type=submit]"));
            delete waiting.dataset.sure;
        }
    }
});

document.addEventListener("submit", function (event) {
    const form = event.target;
    if (form.dataset.confirm && !form.dataset.sure) {
        event.preventDefault();
        waiting = form;
        document.getElementById("question").textContent = form.dataset.confirm;
        document.getElementById("confirm").showModal();
    }
});

document.addEventListener("change", function (event) {
    if (event.target.name === "cover") {
        showPreview();
    }
});

document.addEventListener("animationend", function (event) {
    if (event.animationName === "toast-out") {
        event.target.remove();
    }
});
