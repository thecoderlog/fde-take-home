# fde-take-home

A practice take-home for a forward deployed engineer (FDE) interview. A customer sends you an email and a folder of messy files, and you make something work for them. It runs on your own machine with Python 3. You don't need AWS or an account anywhere.

The customer is Kettlewick, a made-up shop in Chicago that delivers hot suppers. If your supper is late, it's free. They're three weeks behind on working out who gets their money back, and the owner, Dana, wants an app for it by Friday.

Video: [Forward Deployed Engineer Interview: Can You Solve This Customer's Problem?](https://youtu.be/5H7BJ4oDXhk) (The Coderlog, YouTube)

**The video gives away most of the answers.** If you haven't seen it, do the test first. `answers/`, `kit/` and `next-monday/` give them away too.

## Do the test

1. Copy `take-home/` to a folder of its own, so you (or your AI tool) don't trip over the answers.
2. Start the shop's order system from this folder and leave it running:

```
python3 shop.py
```

3. Read `README.md` in your copy, then everything in `customer/`. Give yourself about four hours. That's my guess for a person, and I haven't timed anyone.
4. Hand back a running app, a letter to Dana (`reply.md`) and your code.

## Mark it

With `shop.py` and your app both running:

```
python3 score.py http://127.0.0.1:8000 --reply path/to/reply.md
```

It checks your refund list to the cent and tells you which of the eight planted problems got past you. It can't judge your letter, so read that out loud yourself.

Then let next Monday come. Stop `shop.py`, start it again like this, and score once more:

```
python3 shop.py --monday
python3 score.py http://127.0.0.1:8000 --monday
```

If your app only reads the files when it starts, restart it first.

Last, mark all six stops from the video with `answers/marking-sheet.pdf`, out of 12. For stop 6 you need a friend to ask you the three questions on the sheet.

## What's in here

- `take-home/`: what the candidate gets.
- `shop.py`: the shop's old order system, on your machine. `--log` prints every request your app makes.
- `score.py`: the scorer.
- `next-monday/`: the two files that land the Monday after.
- `answers/`: the eight problems, the refund list, the answer key, the marking sheet, and how Claude Code did on the same test, with its ten letters to Dana.
- `kit/`: the scripts that make the shop, the answer key and the scoring rules.

## What this can't tell you

I made up the shop, the weak and strong answers and the marks. No company has checked them, and I don't know how your interviewer would weigh the six stops. Every planted problem has proof somewhere in the folder, which a real customer won't always give you.

If you want a real company's version, Ethyca publishes one: https://github.com/ethyca/fde-takehome

MIT license. Every name and phone number in the data is made up.
