/**
 * Create a standard labeled input field with error and helper text support.
 */
export function createInput({
    id = "",
    name = "",
    label = "",
    type = "text",
    value = "",
    placeholder = "",
    required = false,
    disabled = false,
    helperText = "",
    error = "",
    onInput = null,
    onChange = null,
} = {}) {
    const wrapper = document.createElement("div");
    wrapper.className = "cst-field";

    const inputId = id || name || `cst-input-${Math.random().toString(36).slice(2, 9)}`;

    if (label) {
        const labelEl = document.createElement("label");
        labelEl.className = "cst-field__label";
        labelEl.htmlFor = inputId;
        labelEl.textContent = label;
        wrapper.appendChild(labelEl);
    }

    const inputEl = document.createElement("input");
    inputEl.className = "cst-field__input";
    inputEl.id = inputId;
    if (name) inputEl.name = name;
    inputEl.type = type;
    inputEl.value = value;
    if (placeholder) inputEl.placeholder = placeholder;
    inputEl.required = Boolean(required);
    inputEl.disabled = Boolean(disabled);

    if (typeof onInput === "function") {
        inputEl.addEventListener("input", onInput);
    }
    if (typeof onChange === "function") {
        inputEl.addEventListener("change", onChange);
    }
    wrapper.appendChild(inputEl);

    const helperEl = document.createElement("span");
    helperEl.className = "cst-field__helper";
    if (helperText) {
        helperEl.textContent = helperText;
        wrapper.appendChild(helperEl);
    }

    const errorEl = document.createElement("span");
    errorEl.className = "cst-field__error";
    wrapper.appendChild(errorEl);

    function setError(message = "") {
        errorEl.textContent = message;
        inputEl.classList.toggle("cst-field__input--error", Boolean(message));
    }

    setError(error);

    wrapper.input = inputEl;
    wrapper.getValue = () => inputEl.value;
    wrapper.setValue = (nextValue) => {
        inputEl.value = nextValue ?? "";
    };
    wrapper.setError = setError;

    return wrapper;
}
