import { createButton } from "../components/Button.js";
import { createDialog } from "../components/Dialog.js";
import { createInput } from "../components/Input.js";
import { createBaseLayout } from "../layouts/BaseLayout.js";
import { apiClient } from "../services/apiClient.js";
import { getCurrentUser, login, logout } from "../services/authService.js";

function openLoginDialog(onSuccess) {
    const form = document.createElement("form");
    form.className = "cst-stack";

    const usernameField = createInput({
        name: "username",
        label: "Username",
        placeholder: "Enter username",
        required: true,
    });
    const passwordField = createInput({
        name: "password",
        label: "Password",
        type: "password",
        placeholder: "Enter password",
        required: true,
    });
    const errorBanner = document.createElement("p");
    errorBanner.className = "cst-field__error";

    const submitBtn = createButton({
        label: "Sign In",
        variant: "primary",
        type: "submit",
    });

    form.appendChild(usernameField);
    form.appendChild(passwordField);
    form.appendChild(errorBanner);
    form.appendChild(submitBtn);

    const dialog = createDialog({
        title: "Sign in to CompSciTrail",
        content: form,
    });

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        errorBanner.textContent = "";
        submitBtn.disabled = true;
        try {
            const user = await login({
                username: usernameField.getValue().trim(),
                password: passwordField.getValue(),
            });
            dialog.close();
            if (typeof onSuccess === "function") {
                onSuccess(user);
            }
        } catch (error) {
            errorBanner.textContent = error.message || "Invalid credentials.";
        } finally {
            submitBtn.disabled = false;
        }
    });

    dialog.open();
}

async function renderHomePage() {
    const appRoot = document.getElementById("app");
    if (!appRoot) return;

    const [user, overview] = await Promise.all([
        getCurrentUser().catch(() => null),
        apiClient.get("/api/public/overview/", { auth: false }).catch(() => ({
            site_name: "CompSciTrail",
            tagline: "Structured Computer Science curriculum, tracks, and courses.",
            track_count: 0,
            course_count: 0,
        })),
    ]);

    const heroCard = document.createElement("section");
    heroCard.className = "cst-card cst-stack";

    const heading = document.createElement("h1");
    heading.textContent = overview.site_name || "CompSciTrail";

    const tagline = document.createElement("p");
    tagline.className = "cst-muted";
    tagline.textContent = overview.tagline;

    const stats = document.createElement("div");
    stats.className = "cst-grid";

    const tracksCard = document.createElement("div");
    tracksCard.className = "cst-card";
    const tracksTitle = document.createElement("strong");
    tracksTitle.textContent = "Published Tracks";
    const tracksValue = document.createElement("p");
    tracksValue.textContent = String(overview.track_count ?? 0);
    tracksCard.appendChild(tracksTitle);
    tracksCard.appendChild(tracksValue);

    const coursesCard = document.createElement("div");
    coursesCard.className = "cst-card";
    const coursesTitle = document.createElement("strong");
    coursesTitle.textContent = "Published Courses";
    const coursesValue = document.createElement("p");
    coursesValue.textContent = String(overview.course_count ?? 0);
    coursesCard.appendChild(coursesTitle);
    coursesCard.appendChild(coursesValue);

    stats.appendChild(tracksCard);
    stats.appendChild(coursesCard);

    const ctaBtn = createButton({
        label: "Explore Curriculum",
        variant: "primary",
        onClick: () => {
            window.location.href = "/curriculum/";
        },
    });

    heroCard.appendChild(heading);
    heroCard.appendChild(tagline);
    heroCard.appendChild(ctaBtn);

    const { shell } = createBaseLayout({
        headerOptions: {
            user,
            onLoginClick: () => openLoginDialog(() => renderHomePage()),
            onLogoutClick: () => {
                logout();
                renderHomePage();
            },
        },
        children: [heroCard, stats],
    });

    appRoot.replaceChildren(shell);
}

renderHomePage();
