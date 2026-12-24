project = "CMCR"
html_title = "CMCR · Research guide"
extensions = ["myst_parser", "sphinxcontrib.mermaid"]
myst_fence_as_directive = ["mermaid"]
myst_enable_extensions = ["dollarmath"]
html_theme = "furo"
html_static_path = ["_static"]
html_css_files = ["layout.css"]
exclude_patterns = ["_build"]
html_theme_options = {
    "source_repository": "https://github.com/ARDev1161/cmcr/",
    "source_branch": "documentation",
    "source_directory": "docs/",
    "light_css_variables": {"color-brand-primary": "#086665", "color-brand-content": "#086665"},
    "dark_css_variables": {"color-brand-primary": "#76e5cf", "color-brand-content": "#76e5cf"},
}
