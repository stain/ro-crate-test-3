---
types: [IceCreamShop]
---

# Ice cream shop

An ice cream shop described by the crate.

## Properties

| Property       | Level | Count | Value           | Description                                  |
|----------------|-------|-------|-----------------|----------------------------------------------|
| `name`         | MUST  | 1     | text            | The name of the shop.                        |
| `hasMenu`      | MUST  | 1..*  | [Menu](Menu.md) | A structured menu offered by the shop.       |
| `description`  | MAY   | 0..1  | text            | A short description of the shop.             |
| `address`      | MAY   | 0..1  | text            | The shop's address, as text.                 |
| `openingHours` | MAY   | 0..*  | text            | Opening hours using schema.org's day and time format. |
