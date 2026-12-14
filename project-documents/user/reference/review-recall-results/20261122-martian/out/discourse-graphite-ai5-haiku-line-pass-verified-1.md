## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 6 findings | $0.0405 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0027 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |
| verify haiku-xhigh > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 2 / disputed 1 / undecided 0 | $0.0466 |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0989 |
| verify haiku > sol-r | verify | sol-r | openai/gpt-6.1-sol | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0027 |
| verify haiku > sol-r > opus-high | verify | opus-high | claude-opus-5-5 | ok | confirmed 0 / disputed 1 / undecided 0 | $0.0241 |

### Not gating

| Reviewer | Category | Severity | Location | Title | Disputed by |
|---|---|---|---|---|---|
| haiku-xhigh | correctness | CONCERN | app/assets/stylesheets/common/base/topic.scss:29-35 | Mobile header can overflow because the extra-info wrapper can no longer shrink | sol-r: Mobile styles hide `.extra-info`, including its category badge, so that content cannot impose the claimed minimum width.; opus-high: The mobile stylesheet sets `.extra-info { display: none; }` (`mobile/topic-post.scss:365-367`), and that element holds everything inside the wrapper, including the category badge (`header-extra-info.hbs:1-19`), so on mobile the wrapper's minimum width is zero and it cannot push the panel off-screen. |
| haiku | correctness | CONCERN | app/assets/stylesheets/common/foundation/mixins.scss:121 | `align-items` mixin emits a nonexistent `-ms-align-items` property | sol-r: The invalid declaration is ignored harmlessly; the preceding `-ms-flex-align` already supplies IE alignment.; opus-high: ms-align-items` really isn't a valid property, but browsers just ignore it. `-ms-flex-align` on the line above still gives IE its alignment, so this is harmless dead CSS, not a behavior defect. |
