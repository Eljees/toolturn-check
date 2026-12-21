# Contributing a failing history

Run `python -m unittest` from the checkout. A small synthetic regression is useful even without a fix. Include the provider, the expected JSON Pointer and the exact CLI command. Replace the whole history with invented data. Remove API keys, private tool names, account IDs and session logs. Never replay a real call in a test.

## Before opening a PR

Check the [portable cases](pairing-cases.json), [existing tests](test_toolturn.py) and open pull requests first. Image ordering and repeated IDs across a developer message are covered by [#3](https://github.com/EwertonLealBR/toolturn-check/pull/3) and [#4](https://github.com/EwertonLealBR/toolturn-check/pull/4).

If your history trimmer fails on a case we missed, share the smallest invented conversation that shows it. Give the message limit, which messages your trimmer kept, and which ones you expected. For a valid history, include the legal start indices, including the empty suffix. For a broken one, include the finding and its path. Run `python -m unittest test_pairing_cases` to check every cut.

An adapter for an SDK's exported history is also welcome. Include the SDK version, a link to its public format, and a synthetic example. Keep third-party dependencies out of the core.

Discuss protocol changes first. Async calls require a different state machine and a separate suffix policy. Include a source and a counterexample for changes to pairing. Update both READMEs if CLI behavior changes.
