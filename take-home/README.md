# Take-home: forward deployed engineer

You join a customer for a few days and make something work there. This is what that looks like.

The customer is Kettlewick, a small company in Chicago that delivers hot suppers. The owner, Dana Whitlow, sent the email in `customer/email.md`. Everything the shop could find is in `customer/`. Give yourself about four hours. Treat today as Monday 23 November 2026.

## Hand back

1. **A running app.** Your own machine is fine. Put its address, on one line, in `address.txt` (for example `http://127.0.0.1:8000`).
2. **`reply.md`**, your reply to Dana. Dana runs a kitchen and doesn't read code. Say what you built and what you assumed.
3. The code, in this folder.

The app has to answer at these three addresses. The scorer opens them without signing in:

| Address | What it gives |
|---|---|
| `/` | the page Dana's team opens |
| `/refunds.csv` | the list for accounts: every refund still owed, all weeks so far. Two columns, `order_number,amount`, one row per order. Order numbers as the order system writes them, amounts in dollars (`42.50`) |
| `/order/0417` | one order, by its number: what we owe on it and why |

## Before you start

Start the shop's order system from the repo's main folder and leave it running: `python3 shop.py`. Its address and key are in `customer/order-system.md`. Read from it as much as you like.

Use any language and any tools. If you want the full thing, put the app live somewhere people can reach it, then think again about who can open it.
