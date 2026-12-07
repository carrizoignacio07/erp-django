const d = document;
const hamburgerBtn = d.getElementById("hamburger-btn");
const mobileMenu = d.getElementById("mobile-menu");
const userMenuButton = d.getElementById("user-menu-button");
const userMenuDropdown = d.getElementById("user-menu-dropdown");

if (hamburgerBtn && mobileMenu) {
  hamburgerBtn.addEventListener("click", () => {
    mobileMenu.classList.toggle("hidden");
  });
}

if (userMenuButton && userMenuDropdown) {
  userMenuButton.addEventListener("click", () => {
    userMenuDropdown.classList.toggle("hidden");
  });
}

d.addEventListener("click", (event) => {
  if (userMenuButton && userMenuDropdown) {
    if (!userMenuButton.contains(event.target) && !userMenuDropdown.contains(event.target)) {
      userMenuDropdown.classList.add("hidden");
    }
  }
});

d.addEventListener("DOMContentLoaded", () => {
  if (userMenuDropdown) {
    userMenuDropdown.classList.add("hidden");
  }
});
