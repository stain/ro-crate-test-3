---
types: [Menu]
---

# Menu

A structured menu offered by an ice cream shop.

## Properties

| Property      | Level | Count | Value                    | Description                           |
|---------------|-------|-------|--------------------------|---------------------------------------|
| `name`        | MUST  | 1     | text                     | The name of the menu.                 |
| `description` | MAY   | 0..1  | text                     | A short description of the menu.      |
| `hasMenuItem` | MAY   | 0..*  | [Menu item](MenuItem.md) | An item listed on the menu.           |
