import { createButton } from "./Button.js";

const DEFAULT_NAV_ITEMS = [
    { label: "Home", href: "/" },
    { label: "Curriculum", href: "/curriculum/" },
    { label: "Courses", href: "/curriculum/courses/" },
];

/**
 * Create the common website navigation header.
 */
export function createHeader({
    brandName = "CompSciTrail",
    navItems = DEFAULT_NAV_ITEMS,
    currentPath = window.location.pathname,
    user = null,
    onLoginClick = null,
    onLogoutClick = null,
} = {}) {
    const header = document.createElement("header");
    header.className = "cst-header";

    const container = document.createElement("div");
    container.className = "cst-container cst-header__inner";

    const brand = document.createElement("a");
    brand.className = "cst-header__brand";
    brand.href = "/";
    brand.textContent = brandName;

    const nav = document.createElement("nav");
    nav.className = "cst-header__nav";
    nav.setAttribute("aria-label", "Primary navigation");

    for (const item of navItems) {
        const link = document.createElement("a");
        link.className = "cst-header__link";
        if (item.href === currentPath) {
            link.classList.add("cst-header__link--active");
        }
        link.href = item.href;
        link.textContent = item.label;
        nav.appendChild(link);
    }

    const actions = document.createElement("div");
    actions.className = "cst-header__actions";

    if (user) {
        const badge = document.createElement("span");
        badge.className = "cst-muted";
        badge.textContent = user.username || "Signed in";
        actions.appendChild(badge);

        actions.appendChild(
            createButton({
                label: "Sign Out",
                variant: "secondary",
                size: "sm",
                onClick: onLogoutClick,
            })
        );
    } else if (typeof onLoginClick === "function") {
        actions.appendChild(
            createButton({
                label: "Sign In",
                variant: "primary",
                size: "sm",
                onClick: onLoginClick,
            })
        );
    }

    container.appendChild(brand);
    container.appendChild(nav);
    container.appendChild(actions);
    header.appendChild(container);
    return header;
}
