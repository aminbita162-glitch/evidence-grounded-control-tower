# Configuration Reference

Generated from `schemas/config.json`. Never edit this file.

Per-case budget configuration (Part 3 §3.14). A breach yields a recorded ABSTAIN or ESCALATE, never silent truncation.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `max_model_calls` | integer | 20 | max model calls |
| `max_tokens` | integer | 60000 | max tokens |
| `max_wall_time_seconds` | integer | 120 | max wall time seconds |
| `max_tool_calls` | integer | 50 | max tool calls |
| `max_workflow_steps` | integer | 200 | max workflow steps |

Source: `schemas/config.json`.
