document.addEventListener("DOMContentLoaded", () => {
    const cards = document.querySelectorAll(".lesson-card");

    cards.forEach((card, index) => {
        card.style.animationDelay = `${index * 60}ms`;
        card.classList.add("ready");
    });

    console.log("CODEFORGE C++ Academy loaded.");
});
