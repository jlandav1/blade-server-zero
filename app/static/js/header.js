document.addEventListener("DOMContentLoaded", function () {
    const hamburger = document.getElementById("hamburger");
    const menu = document.getElementById("Menu");

    function ShowHide(element) {
        const menu = document.getElementById("Menu");
    
        element.classList.toggle("change");
    
        if (menu.style.display === "none" || menu.style.display === "") {
            menu.style.display = "block";
            const rect = element.getBoundingClientRect();
            menu.style.top = `${rect.bottom + window.scrollY + 10}px`;
            menu.style.left = `${rect.left + window.scrollX}px`;
        } else {
            menu.style.display = "none";
        }
    }
    
    hamburger.addEventListener("click", function () {
        ShowHide(this);
    });

    document.addEventListener("click", function (event) {
        if (!hamburger.contains(event.target) && !menu.contains(event.target)) {
            menu.style.display = "none";
            hamburger.classList.remove("change");
        }
    });

    window.addEventListener("resize", function () {
        if (menu.style.display === "block") {
            const rect = hamburger.getBoundingClientRect();
            menu.style.top = `${rect.bottom + window.scrollY + 10}px`;
            menu.style.left = `${rect.left + window.scrollX}px`;
        }
    });
});