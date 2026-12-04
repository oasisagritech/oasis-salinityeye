"""Validate the opt-in context before opening the serial port or output file."""
import json
from pathlib import Path


def load_context(path):
    schema = json.loads(Path(__file__).with_name("trial-context.schema.json").read_text())
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict) or set(data) != set(schema["required"]):
        raise ValueError("context must contain exactly the documented fields")
    for key, rule in schema["properties"].items():
        value = data[key]
        if key == "amendment_batch_id" and data["treatment"] == "control":
            if value is not None:
                raise ValueError("control requires null amendment_batch_id")
            continue
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"missing {key}")
        if "enum" in rule and value not in rule["enum"]:
            raise ValueError(f"unknown {key}")
    if data["plot_id"] == data["paired_plot_id"]:
        raise ValueError("pair must refer to two distinct plots")
    return {"trial_schema": "1", **{k: data[k] for k in schema["required"]}}
