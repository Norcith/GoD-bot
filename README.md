Refactor counter: 7
*Apologies for the messy commit history*

This branch is for the port to discord.py and the refactoring of the refactored refactors. It'll be merged once the leaderboard and achieve commands are done. No achievements for now.
I am too lazy to write a repo description for now and I don't even need to

---

# Notes:
**DO NOT DELETE THE DISCORD-PY BRANCH** (Idk if main is the correct one yet)
- Guesses ≠ Premoves
- Guess detection = Reactions ≠ Messages
- **No user inputs in SQL f-strings**
- Use Messageables when possible

# FIXMEs
- Bot close
- Interaction sync problem

# TESTs

# TODOs
- Add popping of db if wins is <=0
- Add if_role util function
- Make config reloadable
- Add stop dev command back
- Proper logging

## Achievements:
- Dreamcrusher
- Pure. Genius. Strategy.
- Flawless
- Already?
- Brilliant?
- Brilliant.
- Back to back!
- Let others win!
- Severely Damaged Target
- Fell Off Hard
- I always comeback.
- Wasted talent
- Trust the process.
- Completionist
- True Completionist
- Collector
- Collector+
- Collector++
- Those who forget history are doomed to repeat it
- I am so lonely…
- On point!
- Patience is key
- Slow and steady…
- (Special Guest!)
