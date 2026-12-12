/**
 * Create a reusable action button element.
 */
export function createButton({
    label = "",
    variant = "primary",
    size = "md",
    type = "button",
    disabled = false,
    ariaLabel = "",
    className = "",
    onClick = null,
} = {}) {
    const button = document.createElement("button");
    button.type = type;
    button.disabled = Boolean(disabled);
    button.textContent = label;
    button.className = `cst-btn cst-btn--${variant} cst-btn--${size}`;
    if (className) {
        button.className += ` ${className}`;
    }
    if (ariaLabel) {
        button.setAttribute("aria-label", ariaLabel);
    }
    if (typeof onClick === "function") {
        button.addEventListener("click", onClick);
    }
    return button;
}
