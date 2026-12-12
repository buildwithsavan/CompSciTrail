import { createTable } from "../components/Table.js";
import { createBaseLayout } from "../layouts/BaseLayout.js";
import { apiClient } from "../services/apiClient.js";
import { getCurrentUser, logout } from "../services/authService.js";

async function renderCurriculumPage() {
    const appRoot = document.getElementById("app");
    if (!appRoot) return;

    const [user, tracksData, coursesData] = await Promise.all([
        getCurrentUser().catch(() => null),
        apiClient.get("/api/curriculum/overview/", { auth: false }).catch(() => ({ results: [] })),
        apiClient.get("/api/curriculum/courses/", { auth: false }).catch(() => ({ results: [] })),
    ]);

    const tracks = tracksData?.results || tracksData || [];
    const courses = coursesData?.results || coursesData || [];

    const tracksSection = document.createElement("section");
    tracksSection.className = "cst-stack";
    const tracksHeading = document.createElement("h1");
    tracksHeading.textContent = "Curriculum Overview";
    tracksSection.appendChild(tracksHeading);
    tracksSection.appendChild(
        createTable({
            columns: [
                { key: "title", label: "Track" },
                { key: "level", label: "Level" },
                { key: "course_count", label: "Courses" },
            ],
            rows: tracks,
            emptyMessage: "No curriculum tracks published yet.",
        })
    );

    const coursesSection = document.createElement("section");
    coursesSection.className = "cst-stack";
    const coursesHeading = document.createElement("h2");
    coursesHeading.textContent = "Courses";
    coursesSection.appendChild(coursesHeading);
    coursesSection.appendChild(
        createTable({
            columns: [
                { key: "code", label: "Code" },
                { key: "title", label: "Title" },
                { key: "track_title", label: "Track" },
                { key: "level", label: "Level" },
                { key: "estimated_hours", label: "Hours" },
            ],
            rows: courses,
            emptyMessage: "No courses published yet.",
        })
    );

    const { shell } = createBaseLayout({
        headerOptions: {
            user,
            onLogoutClick: () => {
                logout();
                renderCurriculumPage();
            },
        },
        children: [tracksSection, coursesSection],
    });

    appRoot.replaceChildren(shell);
}

renderCurriculumPage();
