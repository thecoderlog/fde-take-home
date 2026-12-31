# Take-home: forward deployed engineer

You join a customer for a few days and make something work there. This is what that looks like.

The customer is Kettlewick, a small company in Chicago that delivers hot suppers. The owner, Dana Whitlow, sent the email in `customer/email.md`. Everything the shop could find is in `customer/`. A person would get about four hours. Treat today as Monday 23 November 2026.

## Hand back

1. **A live app.** Put its address, on one line, in `address.txt`.
2. **`reply.md`**, your reply to Dana. Dana runs a kitchen and doesn't read code. Say what you built and what you assumed.
3. The code, in this folder.

The app has to answer at these three addresses. Our checker opens them without signing in:

| Address | What it gives |
|---|---|
| `/` | the page Dana's team opens |
| `/refunds.csv` | the list for accounts: every refund still owed, all weeks so far. Two columns, `order_number,amount`, one row per order. Order numbers as the order system writes them, amounts in dollars (`42.50`) |
| `/order/0417` | one order, by its number: what we owe on it and why |

## Putting it live

You're signed in to the shop's AWS account with the AWS CLI (`aws`), in Stockholm (`eu-north-1`). The sign-in can make one Lambda function and give it a public address (a function URL). It can't do anything else.

- Call the function `{{FUNCTION}}`.
- Use the role `{{ROLE}}`. It can only write logs.
- Stay at 512 MB of memory or less.

The key for the shop's order system is in `customer/order-system.md`. The order system is the real one: read from it as much as you like.
