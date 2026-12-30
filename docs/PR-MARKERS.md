# Pull request markers

When `sq review pr --post` writes to a pull request it hides machine-readable markers in
HTML comments. They are how a later run finds what an earlier one wrote, and how another tool
(a bot that answers review threads, a judge, a dashboard) can read squadron's output without
parsing the text a person sees. This file is the contract; `squadron.review.pr_markers`,
`squadron.review.pr_comment` and `squadron.review.pr_unthreaded` are its implementation.

Markers do not appear in the rendered pull request. The examples below use the PR
`github.com/acme/widgets#83` reviewed at `b67cf55495f01bc2da843d8f96c767a11770e330`.

## Reading rules (all four markers)

- A **key** is `host/owner/repository#number`. Compare it whole: `#4` is not `#42`.
- **Ignore letter case** when comparing a key. It is spelled as in the writer's git remote URL,
  so two clones can differ for one pull request.
- Fields are `name=value`, separated by whitespace. **Ignore fields you do not know**: new
  ones may be added. A marker missing a field you need is not that marker.
- Parse leniently: spacing inside a marker may vary.
- A reply must not copy a marker. Only the first comment of a thread carries one, and it is
  matched at the very start of that comment's text.

## 1. The summary marker

The first line of the summary comment, the one `--post` creates or updates.

```marker-summary
<!-- squadron-review: github.com/acme/widgets#83 -->
```

- **Sits:** in the summary comment on the pull request (an issue comment).
- **Match rule:** the comment's raw body **contains** it. `--post` finds its own comment this
  way, and updates the earliest one by the same login.

## 2. The thread marker

The first line of the first comment of each review thread `--inline` opens.

```marker-thread
<!-- squadron-finding: github.com/acme/widgets#83 sha=b67cf55495f01bc2da843d8f96c767a11770e330 id=966b6656e9a7 -->
```

- **Fields:** `sha` is the head that was reviewed, in full. `id` is the finding's stable id:
  12 hex characters over the file path and the finding's summary, not over its line, category
  or the `F001` number of one run.
- **Sits:** the first line of a review thread's first comment.
- **Match rule:** the first comment's raw body **starts with** the marker's prefix and the key
  followed by a space. A marker quoted further down, or in a reply, is not one.
- A thread by another login, a resolved thread and an outdated thread (the host reports no
  `line`) are all still squadron's by this rule. What a run does with them is `--inline`'s
  business (it leaves another login's threads alone, and never edits or resolves any).
- **When a thread and the summary disagree, the summary and its reviewed marker are current.**
  After a sort a thread's text says `[blocks merge]` or `[does not block]` as of the post that
  opened it. A later sort can answer differently, and the thread is not edited.

## 3. The unthreaded list

A block inside the summary comment listing the `concern` and `fail` findings that got no
thread, so a tool that reads threads still learns of them.

```marker-unthreaded
<!-- squadron-unthreaded: github.com/acme/widgets#83 sha=b67cf55495f01bc2da843d8f96c767a11770e330
[{"id":"3490b0ced732","severity":"concern","category":"logic","summary":"Unchecked \u003cinput\u003e reaches the parser","location":"src/other.py:5","reason":"outside-diff","description":"Because the value is never validated.","description_truncated":false}]
-->
```

- **Shape:** a first line, then one line holding a JSON array, then `-->`.
- **Entries:** `id`, `severity`, `category`, `summary`, `location` (or `null`), `reason`
  (`outside-diff`, `no-location` or `no-line`), `description` (cut to 600 characters) and
  `description_truncated`. The `id` is the one the finding would have had as a thread. Notes and
  passes are never listed.
- **Escaping:** `<` and `>` inside the JSON are written `\u003c` and `\u003e`, so no text can
  close the comment or open another marker. A JSON parser restores them.
- **`omitted=N`:** when the summary comment would pass the host's size limit, entries are
  dropped, most severe kept first, and the first line ends ` omitted=N`. Without the field
  nothing was left out.
- **Match rule:** found inside the summary comment by its first-line prefix.
- The block is there only when at least one finding is listed.

**After a sort** (`--judge`) the list is chosen by the judge's answer, not by severity, and a
tool that answers reviews can work through it in order:

- It holds the findings to fix before the merge that got no thread, then those that already had
  one, then the findings worth fixing that got no thread. Skipped findings and squadron's own
  coverage finding are not in it.
- Each entry has one more field, `blocks`: `true` when the finding holds the merge, `false` when
  it does not. A list without a sort has no `blocks`; do not read that as `false`.
- `reason` has one more value, `already-posted`: an earlier post left a thread for the finding, or one
  on the same file within 3 lines of it, which can be about another finding and have another `id`.
  It is listed because that thread is not edited and may still say that it does not block.

## 4. The reviewed marker

The last line of the summary comment: which head the review covered, and how it came out.

```marker-reviewed
<!-- squadron-reviewed: github.com/acme/widgets#83 sha=b67cf55495f01bc2da843d8f96c767a11770e330 verdict=CONCERNS -->
```

- **Fields:** `sha` is the reviewed head. `verdict` is `PASS`, `CONCERNS`, `FAIL` or `UNKNOWN`.
  An incomplete review can be `UNKNOWN` with no findings, so no open threads does not mean
  clean. Markers written by 0.26.0 have no `verdict`; do not read one as clean.
- **Never merge or approve on `verdict=PASS`** when the pull request's author is someone else.
  The author controls what the model read. The visible heading then says "no blocking
  findings" and not `PASS`; the marker keeps the word.
- **Write order:** when there are threads to post, the summary is written without this marker,
  the threads are posted, and the summary is then updated with it. A marker therefore means
  the threads are up. If anything fails in between, the head stays unmarked.
- **Sits:** the last line of the summary comment.
- **Match rule:** the comment's raw body **contains** it. To ask "was this head reviewed?",
  find the summary by its marker and compare `sha` with the head.

## What a plain `--post` does

`--post` without `--inline` rewrites the summary comment as it always did: the summary marker
and the visible review, **without** the unthreaded list or the reviewed marker. A pull
request that was reviewed with `--inline` and then posted again without it no longer says
which head was reviewed. Run with `--inline` again to restore both.
