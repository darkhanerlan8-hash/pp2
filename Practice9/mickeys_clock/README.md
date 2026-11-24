# Mickey's Clock

Shows the current system time (minutes and seconds) with two gloved hands.

- **Right hand (long)** = minutes
- **Left hand (short)** = seconds
- The display refreshes every second, synced to the system clock.
- Hands are turned with `pygame.transform.rotate()` and re-centred so they spin around the dial centre.
- Leap seconds (`:60`) are clamped to 59.

`images/mickey_hand.png` points straight up and its centre is the pivot point. Replace it with your own hand image of the same layout if you like.

Run: `python main.py`
