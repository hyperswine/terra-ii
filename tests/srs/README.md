# Requisition allowance

The model follows one player's normal once-per-turn requisition through saving,
resuming and the other player's turn. It assumes an affordable draw, a card in
the deck and space in hand. The first field tracks the game's used flag. The
second counts actual successful draws independently. The owner's next turn
resets both. Stock, card identity, other logistics rules and experimental
unlimited requisition are outside this model.

With FP-RISC 0.24 and the optional Spot helper on PATH (or set SRS_SPOT to its
path), run from the repository root:

```sh
fpr srs check tests/srs/requisition.srs
fpr srs check tests/srs/requisition-reset-bug.srs
```

The first command verifies both properties. The second must exit 1 with a
violation of oncePerTurn: draw, save, broken resume, draw. The independent
witness still counts the first draw. The matching regression in
`tests/balance/logistics-check.fpr` exercises the real action, save codec and
turn transition. The SRS checker verifies the finite model only.
