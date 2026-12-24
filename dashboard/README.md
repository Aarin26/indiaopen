# Streamlit dashboard

Use the verified metrics and published extracts from data/dashboard. Link each chart to its definition and check filtered results against SQL before deployment.

## Visual design

The dashboard uses a slate blue page background, muted teal KPI cards, softly tinted charts, navy text and teal as its primary accent. City lines have distinct colors that remain legible on the chart. The interface uses full business metric names and displays the date range, IST timezone and INR units above the figures. The palette is configured in `.streamlit/config.toml`, with layout refinements in `dashboard/app.py`.

The Streamlit render check passes with six metric cards, three sidebar dropdowns, one week slider and no application exceptions. The KPI cards use a three-column grid so long currency values remain visible. Day and night have separate charts with independent scales.

The user screenshot exposed low-contrast filter controls, truncated KPI values and excessive empty chart space. Those issues prompted the current layout. A fresh browser screenshot is still needed before public deployment because the browser access host was unavailable during this review.
