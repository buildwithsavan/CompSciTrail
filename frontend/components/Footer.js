const DEFAULT_FOOTER_LINKS = [
    { label: "Home", href: "/" },
    { label: "Curriculum", href: "/curriculum/" },
    { label: "Courses", href: "/curriculum/courses/" },
];

/**
 * Create the common website footer section.
 */
export function createFooter({
    brandName = "CompSciTrail",
    links = DEFAULT_FOOTER_LINKS,
    year = new Date().getFullYear(),
} = {}) {
    const footer = document.createElement("footer");
    footer.className = "cst-footer";

    const container = document.createElement("div");
    container.className = "cst-container cst-footer__inner";

    const copyright = document.createElement("span");
    copyright.textContent = `© ${year} ${brandName}. Computer Science learning roadmap.`;

    const linkGroup = document.createElement("div");
    linkGroup.className = "cst-footer__links";
    for (const item of links) {
        const anchor = document.createElement("a");
        anchor.href = item.href;
        anchor.textContent = item.label;
        linkGroup.appendChild(anchor);
    }

    container.appendChild(copyright);
    container.appendChild(linkGroup);
    footer.appendChild(container);
    return footer;
}
