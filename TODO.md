When you raise LoggableError("role") inside an except, write except discord.HTTPException as e: raise LoggableError("role") from e. from e keeps the original traceback attached, so the handler’s logging.error(..., exc_info=error) shows the real cause. Use one convention: ReportableError for “your input was wrong”, LoggableError for “something broke”, and both in the handler above.


# Notes:

- Weights: 
  - Win:
    - 0: Doesn't require hints
    - 2: Generates data that may be necessary to others

- Only ReportableError and predicate checks are handled automatically GENERATED FROM A COMMAND
- Guesses ≠ Premoves
- Guess detection = Reactions ≠ Messages
- No user inputs in SQL f-strings (duh)
- Use Messageables when possible

# DRAFTs:
- Achievement candidates channel?
- When logging, maybe use same output/handling pattern for reportableerror and loggableerror

# FIXMEs

# TESTs

- Check if new decorator works

# TODOs
- Add a lock for db operations
- INtercept discord.py logs and send them to loguru
- ACHIEVEMENTS!!
- Add a reset command for achievements and other db stuff
- Actual logging
- Add more commands for cog/config manipulation

## Achievements:

- ~~Back to back! - Win back to back - 10k~~
- ~~Let others win! - Win back to back to back - 20k~~
- ~~Dreamcrusher - Break someone’s back to back streak - 10k~~

- ~~Pure. Genius. Strategy. - Win with a premove - 40k~~
- Frenzy - Premove 5 times in one round - 10k

- Flawless - Get a streak of 8 guesses without any inaccuracies, mistakes or blunders - 5k
- Brilliant? - Get two great guesses in a row - 10k
- Brilliant. - Get a brilliant guess - Nothing
- Completionist - Get at least five different reactions in one round - 15k
- True Completionist - Get ALL the possible reactions in one round - 25k
- I always comeback. - Win a round after getting three blunders - 10k
- Wasted talent - Get two brilliant reactions in a round, but don’t win that round - 15k
 
- Already? - Win a round less than 10 minutes after the round started - 20k
- On point! - Guess EXACTLY 60 minutes after your last guess - 5k
- Fell Off Hard - Get a blunder in the first five minutes of a round - Nothing

- Copymachine - Guess the exact same item as the person before you - Nothing
- One man’s trash is another man’s treasure - Win a round with an item that has been guessed in the previous round by another player - 10k
- Trust the process. - Guess the item that won the last round - Nothing
- I am so lonely… - Guess three times in a row, with at most one other person’s guess in between your guesses - 10k

- Collector - Get 10 green achievements - 20k
- Collector+ - Get 10 yellow achievements - 50k
- Collector++ - Get 10 red achievements - 100k

- Severely Damaged Target - Win a round in which you guessed at least 15 times - 5k
- Patience is key - Win a round with three or more hints in one guess - 25k
- Slow and steady… - Win a round that lasted 7 hints or more - 15k

- _Guess AND Die! - Win a round and then don’t send anything in the guess-or-die channel for 24 hours - Nothing_
- _@Infected? - Guess frogspawn - Nothing_
- _@Following the meta. - Premove potato (only one achievement will be given per premove session) - Nothing_
- _Those who forget history are doomed to repeat it - Have all of your guesses in a round be mistakes (at least 5)(All guesses must be different)- Nothing_
