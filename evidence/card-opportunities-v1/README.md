# Card opportunities under the existing shuffle

Run `python design/useful_cards.py` from Terra II with the dependencies of the draw study. The native game scorer includes the promoted Mobile Convoy MkII delivery valuation. The trials use the current decks, the original shuffle, 128 matched deal blocks starting at 185000, every distinct faction pairing and both seat orders. Each setup has 1,536 games and 768 appearances per faction. Both seats use the same policy.

## What the card counts mean

Each card type counts once per owning-side game at each stage. Affordability uses the cheapest valid row price. Legal means at least one open legal deployment. For each card type the audit records the first decision where that deployment was legal and the AI chose something else. The chosen-instead table includes attacks, other tactics and ending the turn. The timing columns track the next call of that card type after that decision, including a later decision in the same turn. Duplicate copies are indistinguishable. Unplayed includes matches that ended quickly, which are also counted separately. Holding a card is not inherently a mistake.

## Southern Empire

The two-turn metric starts with an actual turn-one deployment. On turn two, the audit checks whether a complementary deployment was legal at any decision and whether the AI made it. Complementary means generator plus attacker in either order, or Field Commissar plus a different attacking unit. This measures sequences reached by the policy and does not search alternate turn-one plays.

## Experimental effects

A face-up Continuous Surveillance Wing arriving in front repairs each damaged hard ally in the forward row for one HP. Radiant Almoners arriving with no wounded friendly unit grants a non-stacking ward that absorbs one point from the next unit damage resolved through the combat damage handler and expires at the start of the owner's next turn. ENV and direct HQ damage bypass the ward. No cards in the live game receive these effects.

The first two experiments keep the existing deployment scorer. The other two also let it value each immediately repairable HP, or a newly available ward, at eight score points. This matches the existing heal valuation. Each trial changes one faction at a time. Games between other factions are required to reproduce the control. Intervals in trials.csv are paired, deal-block bootstrap intervals. These results describe the tested AI rather than human-play preferences.
