/** @odoo-module **/

import { registry } from "@web/core/registry";

function applyTheme() {
    const style = document.createElement("style");
    style.innerHTML = `
        .o_main_navbar {
            background: linear-gradient(90deg, #0f766e, #14b8a6) !important;
            color: #ffffff !important;
        }

        .o_main_navbar a {
            color: #ffffff !important;
        }

        .o_main_navbar a:hover {
            background-color: rgba(255,255,255,0.15) !important;
        }

        .btn-primary {
            background-color: #14b8a6 !important;
            border-color: #0d9488 !important;
        }

        .o_action_manager {
            background-color: #f0fdfa !important;
        }
    `;
    document.head.appendChild(style);
}

registry.category("services").add("hospital_theme", {
    start() {
        applyTheme();
    },
});