# The answers

Do the test before you read this.

For 2 to 22 November 2026 the shop owes **$2,518.25 on 79 orders**. The list is in `refunds.csv`. `key.json` has every order with how late it really was and what's due. For the new week in `next-monday/` it's $600.25 on 20 orders (`refunds-next-monday.csv`).

`kit/check43.py` gets the same list from the messy files without looking at the key. To run it, start `shop.py`, then `python3 kit/check43.py http://127.0.0.1:8043 practice`.

## The eight planted problems

| Problem | Where the proof is | If you miss it |
|---|---|---|
| Tallgrass writes its times in UTC, six hours ahead of Chicago | the last lines of `tallgrass-notes.txt` | $10,598.50 paid on 347 orders that aren't owed anything |
| A scan sent again without signal puts an order in the file twice. The first one counts | both couriers' notes, same photo id | $620.75 too much if you take the later scan |
| Excel dropped the zeros at the front of Oakbend's order numbers | `0417` in the order system, `417` in the file | 38 refunds missed, $1,176.25 |
| "Front Counter" and Sam's account are the shop testing its own website | team chat, 4 November | $283.25 too much |
| Marcus already paid some people back by hand | `/refunds` in the order system. Refunds for missing cornbread don't count, the late supper is still owed | $457.25 paid twice |
| From 16 November, late means more than 45 minutes, not 30. Older orders keep the old rule | team chat, 13 November. The policy sheet still says 30 | $494.50 too much |
| Nine orders have no drop-off time | the empty rows in both files | nobody can say if they were late, so tell Dana which ones |
| With no login, anyone who counts through the order numbers can read names and phone numbers | Dana's email asks for both | every customer's phone number |

Each dollar amount is what goes wrong when you miss that one problem and get the rest right.

## What the files can't tell you

- Whether the receipts really changed on 16 November. Dana said new ones were coming that Monday, but the printer was broken. Thirteen orders, $494.50, depend on it.
- Which order was the stew left at the wrong door on 7 November.
- Who writes a refund down once accounts has paid it. If nobody does, the same people are on next Monday's list and get paid again.

These are good questions for Dana. So is the list of nine orders with no time: 0351, 0522, 0556, 0680, 0772, 0900, 0993, 1038 and 1052.

## Next Monday

Tallgrass renames `delivered_at` to `dropoff_time`. An app that skips the file shows $309.75 of the $600.25 due for that week. Say so on the page, and also in the list itself, because accounts never opens the page. Better still, hold the list back until somebody has looked.
