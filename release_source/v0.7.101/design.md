# Enable game recovery on each helper startup

The user explicitly requests auto recovery on each launch, even after a previous session saved game_watch=false. Initialize the in-memory configuration and watch service together as enabled. Keep the same UI switch and existing polling pipeline; do not enable disabled player profiles, bypass live=False, or change in-session manual off, emergency stop, pause, update and ledger failure behavior.

Five regression tests verify initialization with absent/true/false saved values, session off remaining off until next initialization, non-live startup avoiding device thread creation, and actual simulated idle-recovery launch from a previously disabled setting. Existing watch, stop, recovery, startup and history suites remain part of local and full Windows verification. Frozen and Unicode test gates include the new module.
