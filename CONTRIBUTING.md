# Contributing a failing history

Run `python -m unittest` from the checkout. A small synthetic regression is useful even without a fix. Include the provider, the expected JSON Pointer and the exact CLI command. Replace the whole history with invented data. Remove API keys, private tool names, account IDs and session logs. Never replay a real call in a test.

Good first contributions:

* Add a test for a Claude user message containing both an image block and a tool result, in both orders. Explain the expected finding using the [provider guide](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls).
* Add a deterministic test for three assistant groups sharing a call ID across groups, with an interleaved developer message outside the groups. Check cuts on both sides of that boundary.
* Propose a tiny adapter for a specific SDK's exported history with an invented fixture, pinned SDK version and its public format documentation. Keep third-party dependencies out of the core.

Discuss protocol changes first. Async calls require a different state machine and a separate suffix policy. Include a source and a counterexample for changes to pairing. Update both READMEs if CLI behavior changes.
