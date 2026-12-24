# Streamlit dashboard

Use the verified metrics and published extracts from data/dashboard. Link each chart to its definition and check filtered results against SQL before deployment.

## Visual design

The dashboard uses a light slate background, white metric cards, navy text and teal as its primary accent. City lines have distinct colors that remain legible on a white chart. The interface uses full business metric names and displays the date range, IST timezone and INR units above the figures. The palette is configured in `.streamlit/config.toml`, with layout refinements in `dashboard/app.py`.

The Streamlit render check passes with six metric cards, four sidebar filters and no application exceptions. Browser appearance and responsive behavior still require a visual review before public deployment.
