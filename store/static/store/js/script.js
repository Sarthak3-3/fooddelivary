const toggle = document.querySelector("[data-nav-toggle]");
const links = document.querySelector("[data-nav-links]");

if (toggle && links) {
    toggle.addEventListener("click", () => {
        links.classList.toggle("open");
    });
}

document.querySelectorAll(".messages p").forEach((message) => {
    setTimeout(() => {
        message.style.opacity = "0";
        message.style.transition = "opacity .4s ease";
    }, 3500);
});
