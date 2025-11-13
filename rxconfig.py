import reflex as rx

config = rx.Config(
    app_name="crudreflex",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ]
)