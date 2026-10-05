async function loadGUIs() {

    try {

        const response = await fetch("/api/guis");

        if (!response.ok) {
            throw new Error(
                `HTTP error: ${response.status}`
            );
        }

        const guis = await response.json();

        createGUIButtons(guis);

    } catch (error) {

        console.error(
            "Failed to load GUI information:",
            error
        );

    }
}


function createGUIButtons(guis) {

    const guiList = document.getElementById("gui-list");

    guiList.innerHTML = "";

    for (const [name, url] of Object.entries(guis)) {

        const button = document.createElement("button");

        button.className = "gui-button";
        button.textContent = name;

        if (url) {

            button.addEventListener("click", () => {

                window.open(url, "_blank");

            });

        } else {

            button.disabled = true;
            button.textContent = `${name} (Not Ready)`;

        }

        guiList.appendChild(button);
    }
}


async function loadConfig() {

    try {
        const response = await fetch("/api/config");

        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
        }

        const config = await response.json();

        document.title = config.title;

        document.getElementById(
            "portal-title"
        ).textContent = config.title;

        createGUIButtons(config.guis);

    } catch (error) {

        console.error(
            "Failed to load portal configuration:",
            error
        );
    }
}

loadGUIs();
loadConfig();