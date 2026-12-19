const hamburgerButton = document.getElementById("hamburger-btn");
const mobileMenu = document.getElementById("mobile-menu");
const userMenuButton = document.getElementById("user-menu-button");
const userMenuDropdown = document.getElementById("user-menu-dropdown");

function toggleMenu(button, menu) {
  const isHidden = menu.classList.toggle("hidden");
  button.setAttribute("aria-expanded", String(!isHidden));
}

if (hamburgerButton && mobileMenu) {
  hamburgerButton.addEventListener("click", () => toggleMenu(hamburgerButton, mobileMenu));
}

if (userMenuButton && userMenuDropdown) {
  userMenuButton.addEventListener("click", () => toggleMenu(userMenuButton, userMenuDropdown));

  document.addEventListener("click", (event) => {
    if (!userMenuButton.contains(event.target) && !userMenuDropdown.contains(event.target)) {
      userMenuDropdown.classList.add("hidden");
      userMenuButton.setAttribute("aria-expanded", "false");
    }
  });
}
