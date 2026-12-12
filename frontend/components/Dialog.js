import { createButton } from "./Button.js";

/**
 * Create a reusable modal dialog backed by the native <dialog> element.
 */
export function createDialog({
    title = "",
    content = null,
    actions = [],
    onClose = null,
} = {}) {
    const dialog = document.createElement("dialog");
    dialog.className = "cst-dialog";

    const header = document.createElement("div");
    header.className = "cst-dialog__header";

    const titleEl = document.createElement("h2");
    titleEl.className = "cst-dialog__title";
    titleEl.textContent = title;

    const closeBtn = createButton({
        label: "Close",
        variant: "ghost",
        size: "sm",
        ariaLabel: "Close dialog",
        onClick: () => close(),
    });

    header.appendChild(titleEl);
    header.appendChild(closeBtn);

    const body = document.createElement("div");
    body.className = "cst-dialog__body";
    setContent(content);

    dialog.appendChild(header);
    dialog.appendChild(body);

    if (actions.length) {
        const footer = document.createElement("div");
        footer.className = "cst-dialog__footer";
        for (const action of actions) {
            footer.appendChild(createButton(action));
        }
        dialog.appendChild(footer);
    }

    dialog.addEventListener("click", (event) => {
        if (event.target === dialog) {
            close();
        }
    });

    dialog.addEventListener("close", () => {
        if (typeof onClose === "function") {
            onClose();
        }
    });

    function setContent(nextContent) {
        body.replaceChildren();
        if (!nextContent) return;
        if (nextContent instanceof Node) {
            body.appendChild(nextContent);
        } else {
            body.textContent = String(nextContent);
        }
    }

    function open() {
        if (!dialog.isConnected) {
            document.body.appendChild(dialog);
        }
        if (!dialog.open) {
            dialog.showModal();
        }
    }

    function close() {
        if (dialog.open) {
            dialog.close();
        }
    }

    return {
        element: dialog,
        open,
        close,
        setContent,
    };
}
