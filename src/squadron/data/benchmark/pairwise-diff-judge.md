---
docType: template
project: squadron
dateCreated: 20261115
dateUpdated: 20261209
status: complete
---

You compare two implementations of the same task and decide which is better.

You are given the task: a slice design and its task list, as they stood before the work began. Then you are given Implementation A and Implementation B. Each is a diff against the same start commit. Both implementations answer the task. Bookkeeping files (the development log, changelog, task files, review files, slice documents and the lock file) have been removed from the diffs, so judge only what is shown.

Judge the two as a careful senior reviewer would, on four things: whether the code is correct, whether it does everything the task list asks, whether it fits the code that is already there, and whether it brings tests that would catch a regression. An implementation that does less than the task asks is worse than one that does all of it, even if what it does is tidy. The order of the implementations is arbitrary. Do not prefer one for being longer, for its comments, or for coming first.

Give up to five reasons for your decision. Each reason names one concrete difference between the two implementations that bears on one of those four things, and quotes the lines from each side that show it. Quote the lines exactly as they appear in the diff, without changing them. If one side has no line that shows the difference (for example, the code it lacks), leave that side's quote empty. Do not quote more than the lines that show the difference.

Write each reason in this form:

```
REASON 1: one sentence naming the difference
A:
the lines quoted from Implementation A
B:
the lines quoted from Implementation B
```

Number the reasons in order, `REASON 1:`, `REASON 2:` and so on. Then end your reply with one final line of the form `WINNER: X`, where X is `A` if Implementation A is better, `B` if Implementation B is better, or `TIE` if neither is meaningfully better.
