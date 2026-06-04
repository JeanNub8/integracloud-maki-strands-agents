# ChatBot Component with Visualization Support

This ChatBot component supports Plotly.js visualizations.

## Usage

### Plotly.js Visualizations
Plotly.js visualizations can be included using the `plotly` code block format:

```plotly
{
  "data": [
    {
      "x": [1, 2, 3, 4, 5],
      "y": [1, 2, 4, 8, 16],
      "type": "scatter",
      "mode": "lines+markers",
      "marker": { "color": "red" }
    },
    {
      "x": [1, 2, 3, 4, 5],
      "y": [1, 3, 9, 27, 81],
      "type": "scatter",
      "mode": "lines+markers",
      "marker": { "color": "blue" }
    }
  ],
  "layout": {
    "title": "Sample Plotly Chart",
    "xaxis": { "title": "X Axis" },
    "yaxis": { "title": "Y Axis" }
  }
}
```

## Features
- Responsive visualizations that adapt to container size
- Expandable visualizations in a modal view
- Download option for both visualization types
- Automatic detection of visualization type
