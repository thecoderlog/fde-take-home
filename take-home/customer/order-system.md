# The order system

Address: `http://127.0.0.1:8043`
Send the key with every request, in a header: `X-Api-Key: practice`

| Ask for | You get |
|---|---|
| `GET /orders?page=1` | orders, 100 to a page, oldest first. `pages` says how many pages there are |
| `GET /orders/0417` | one order |
| `GET /refunds?page=1` | money the shop has already paid back, by hand, 100 to a page |
| `GET /files` | the couriers' files. Both couriers' files for the week before land here every Monday morning |
| `GET /files/oakbend-2026-11-09.csv` | one file, as the courier sent it |

- Times in the order system are Chicago time.
- If it answers 429, it wants you to slow down. Wait as many seconds as the `Retry-After` header says and ask again.
- It's read-only with this key.

An order looks like this:

```json
{
  "order_number": "0417",
  "placed_at": "2026-11-07 17:05",
  "promised_by": "2026-11-07 18:15",
  "total": 42.5,
  "courier": "Oakbend",
  "customer": {"id": "C-0000", "name": "First Last", "phone": "(312) 555-0100"},
  "items": ["Chicken pot pie", "Apple crumble"]
}
```
