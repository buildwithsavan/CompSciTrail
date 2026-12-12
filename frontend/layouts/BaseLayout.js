import { createFooter } from "../components/Footer.js";
import { createHeader } from "../components/Header.js";

/**
 * Create the shared page layout wrapping Header, main content, and Footer.
 */
export function createBaseLayout({
    headerOptions = {},
    footerOptions = {},
    children = [],
} = {}) {
    const shell = document.createElement("div");
    shell.className = "cst-shell";

    const header = createHeader(headerOptions);
    const main = document.createElement("main");
    main.className = "cst-main";

    const container = document.createElement("div");
    container.className = "cst-container cst-stack";

    const items = Array.isArray(children) ? children : [children];
    for (const child of items) {
        if (child instanceof Node) {
            container.appendChild(child);
        }
    }

    main.appendChild(container);
    const footer = createFooter(footerOptions);

    shell.appendChild(header);
    shell.appendChild(main);
    shell.appendChild(footer);

    return { shell, main: container, header, footer };
}
