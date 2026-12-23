---
docType: reference
project: squadron
dateCreated: 20261223
dateUpdated: 20261223
---

# Triage trial: sample to read

15 random findings from each pile of the 2026-12-23 three-way trial (Sonnet 5.6, `haiku-line-pass` run 1).
Mark any call you would make differently. "Known bug" is the benchmark's severity; its absence does not mean the finding is wrong.

## FIX

- [ ] **Negative-offset slice in the advanced path relies on Django negative indexing, which QuerySet does not support** ([sentry-greptile-ai1](https://github.com/ai-code-review-evaluation/sentry-greptile/pull/1), known bug: High)
  - A superuser or global-access member sending `?optimized_pagination=true` with a negative cursor offset reaches `queryset[negative:stop]`, which Django rejects, so the request returns 500. The branch and its comments claiming negative slicing works should be removed.
- [ ] **Cache status not refreshed after deleting cache in the event-type tab** ([cal.com-ca22532](https://github.com/calcom/cal.com/pull/22532))
  - On the event-type advanced tab (`EventAdvancedTab.tsx:372`, no `onChanged`), deleting a Google Calendar cache never invalidates `connectedCalendars`. The menu keeps showing the old "Last updated" time and "Delete cached data" after the success toast, until something else refetches.
- [ ] **`getCalendarCredentials` stores unconsumed `getCalendar` promises** ([cal.com-ca8087](https://github.com/calcom/cal.com/pull/8087))
  - A `closecom` or `sendgrid` credential with a bad or undecryptable key has a non-`calendar` variant, so its rejecting `getCalendar` promise is created at `CalendarManager.ts:28` and then discarded. This is an unhandled rejection where the synchronous throw used to fail the request; check the variant before calling `getCalendar`.
- [ ] **Booking creation throws for Google Meet with no destination calendar** ([cal.com-ca10967](https://github.com/calcom/cal.com/pull/10967), known bug: High)
  - A Google Meet booking where neither the event type nor the organizer has a destination calendar reaches `mainHostDestinationCalendar.integration` on `undefined`, and booking creation throws a TypeError.
- [ ] **Cancelled or rejected bookings accept new guests** ([cal.com-ca14740](https://github.com/calcom/cal.com/pull/14740))
  - There is no status check, so a stale tab or direct call on a cancelled or rejected booking adds attendees, updates the calendar and sends CONFIRMED invitations for a meeting that isn't happening.
- [ ] **Upgraded realms: client permission checks can reach a null resource** ([keycloak-ke36880](https://github.com/keycloak/keycloak/pull/36880), known bug: High)
  - Disabling admin permissions on a realm keeps the admin-permissions client but makes `getResourceTypeResource` return null. A delegated admin without the needed client role, checking a client with no per-client resource, then gets an NPE in `findByResource` (500 instead of 403); realms initialised before this change that lack the "Clients" resource hit the same path, so return false on null.
- [ ] **OAuth `state` is a constant, so the callback has no CSRF protection** ([sentry-ge67876](https://github.com/getsentry/sentry/pull/67876), known bug: Medium)
  - `pipeline.signature` is an md5 of the view class names, so it is the same for everyone, and `OAuthLoginView` checks only that. A forged callback link with the attacker's `code` and `installation_id` can, when the victim has a pipeline open, pass the sender check and link the attacker's installation to the victim's org; the query `installation_id` also overrides the bound one after OAuth.
- [ ] **Error IDs are paired with the wrong nodestore payloads** ([sentry-greptile-ai5](https://github.com/ai-code-review-evaluation/sentry-greptile/pull/5), known bug: Low)
  - On the Django backend `get_multi` omits missing rows, returns found rows in DB order and appends cache hits last, so `zip(error_ids, events.values())` attaches title, message and timestamp to the wrong error ID when there are several errors. The wrong details and timeline positions are then sent to Seer.
- [ ] **Protocol-relative URLs are mangled, and relative-URL handling is incomplete** ([discourse-graphite-ai4](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/4))
  - Imported articles with protocol-relative image or link URLs (`//cdn…`), common on blogs, are rewritten to `http://host/cdn…`, so they break. Path-relative URLs are also left unresolved and point at the forum.
- [ ] **Blocklist match is case-sensitive, unlike the domain rule beside it** ([discourse-graphite-ai3](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/3), known bug: Critical)
  - `BlockedEmail.where(email: email)` is an exact match and nothing on the signup path normalizes case. Anyone on the blocklist can register by changing capitalization, for example `Bad@spamclub.com` or an upper-cased domain.
- [ ] **`website_name` leaks the website for TL0 users seen anonymously** ([discourse-graphite-ai6](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/6))
  - Anonymous viewers of a TL0 user with a website get `website_name` (host, sometimes plus path) although `website` is withheld, and `user.hbs:66-71` displays it, exposing the hidden (possibly spam) link. Gate it in a correctly named `include_website_name?` with `!scope.restrict_user_fields?(object)`, because the current method lacks the `?` and adding the check there would not take effect.
- [ ] **Shared parser invents a refresh token and drops fields in sync mode** ([cal.com-ca11059](https://github.com/calcom/cal.com/pull/11059))
  - A response without `refresh_token` (optional for Office 365, or stripped by the sync-mode schema) causes the literal `"refresh_token"` to overwrite the real token, so later refreshes fail. Sync mode also strips expiry fields, giving Zoom a NaN `expiry_date`.
- [ ] **Legacy host entries are copied without the model's normalization** ([discourse-graphite-ai10](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/10), known bug: High)
  - A legacy entry such as `http://eviltrout.com` or one with a path, which the old matcher accepted, is inserted verbatim. It never matches `uri.host`, so embedding on that site silently stops working after the upgrade.
- [ ] **Backup codes are compared case- and whitespace-sensitively, but the UI and the stored codes disagree on case** ([cal.com-ca10600](https://github.com/calcom/cal.com/pull/10600), known bug: Medium)
  - Codes are lowercase hex and compared exactly in both login and disable, while the placeholder is uppercase and the text input does not turn off auto-capitalisation. A user typing a valid code with a capital letter, for example one auto-capitalised on mobile, is rejected during account recovery.
- [ ] **Span buffer switches Redis key types under unchanged key names** ([sentry-greptile-ai2](https://github.com/ai-code-review-evaluation/sentry-greptile/pull/2))
  - During a rolling deploy, or while old keys live (TTL 3600s), sorted-set commands hit legacy set keys, and old `sadd` hits new sorted sets, all under unchanged key names. The resulting WRONGTYPE errors break span ingestion and flushing, and can lose buffered spans.

## MENTION

- [ ] **`getClientsWithPermission` misses per-client grants and can return the literal "Clients"** ([keycloak-ke36880](https://github.com/keycloak/keycloak/pull/36880), known bug: High)
  - The method is wrong as described: per-client resources have no type, so only the "Clients" resource matches. Its only caller reaches it only with V1 enabled, which excludes V2, so the claimed crash cannot happen today.
- [ ] **The update endpoint and saveChanges are no-ops** ([discourse-graphite-ai10](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/10))
  - `update` does change nothing, but no template calls `saveChanges`, and hosts are saved through `embeddable_hosts`. This is unused scaffolding with no user-visible effect.
- [ ] **Null-check is applied to `grantType` twice and `rawTokenId` is never checked** ([keycloak-ke37634](https://github.com/keycloak/keycloak/pull/37634), known bug: Critical)
  - True: `AccessTokenContext` checks `grantType` twice and never checks `rawTokenId`. It has no behaviour effect today, because every caller passes a generated ID or a substring of a parsed one.
- [ ] **Email and calendar failures are swallowed and success is reported anyway** ([cal.com-ca14740](https://github.com/calcom/cal.com/pull/14740))
  - The email error is logged without its details and calendar result failures are ignored, but the guests are already saved, so reporting success is largely right. This is mainly a diagnostics gap.
- [ ] **Salesforce failure branch is unreachable** ([cal.com-ca11059](https://github.com/calcom/cal.com/pull/11059))
  - The unreachable branch and always-true guard are dead code, and failures still surface as thrown errors.
- [ ] **OAuth token exchange swallows errors, and network failures are uncaught** ([sentry-ge67876](https://github.com/getsentry/sentry/pull/67876))
  - The uncaught network and HTTP errors and the unlogged parse `except` are real, but they need a GitHub or network failure. The flow still fails closed (a 500 or the error page) and the user can retry.
- [ ] **`Delete` builds a logger with name, kind and method, then puts a different logger into the context** ([grafana-gr90045](https://github.com/grafana/grafana/pull/90045), known bug: Medium)
  - True at `dualwriter_mode3.go:97`, but the only effect is that downstream logs lack the name, kind and method fields. It is a one-word cleanup.
- [ ] **Blanket `rescue nil` swallows every error from the URI parse** ([discourse-graphite-ai6](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/6))
  - The broad `rescue nil` is real, but it wraps only `URI(website.to_s).host`, where returning no name for an unparseable website is evidently intended. Narrowing it is a style improvement.
- [ ] **Raw column names replace the typed where inputs, so schema drift no longer fails compilation** ([cal.com-ca22345](https://github.com/calcom/cal.com/pull/22345))
  - True that raw column names lose compile-time checking, but this comes with the intended move to raw SQL and the names currently match the view.
- [ ] **Public options type is loosened, so team scope without `teamId` compiles and silently returns nothing** ([cal.com-ca22345](https://github.com/calcom/cal.com/pull/22345))
  - The type is looser and team scope without `teamId` now compiles, but zod rejects it and the service fails closed to `1=0`. There are no production callers.
- [ ] **Verifier skips all HTML inside ChoiceFormat blocks** ([keycloak-ke37429](https://github.com/keycloak/keycloak/pull/37429))
  - Choice bodies are stripped before the HTML check for these keys. Exploiting that needs a malicious translation to get through review, and the HTML emails that use `linkExpirationFormatter` are still passed through `kcSanitize` at runtime.
- [ ] **Script writes `../.env` relative to the caller's directory** ([cal.com-ca22532](https://github.com/calcom/cal.com/pull/22532))
  - `../.env` does resolve against the caller's directory, so a run from the repo root writes outside the repo. This is an unreferenced local dev helper, and its output prints the `../.env` path it used.
- [ ] **Filtering on `expr` now runs before variable interpolation, so variable-only queries can reach execution with an empty expression** ([grafana-gr107534](https://github.com/grafana/grafana/pull/107534))
  - True: the shard path now filters on the raw `expr`, so a variable-only query that resolves to empty gets through. With another shardable query this can reach `runSplitQuery` with no requests and throw, but it takes a query consisting solely of an empty-valued variable, which is far-fetched.
- [ ] **Occurrence context discards the computed `schedule_type` display value** ([sentry-ge80528](https://github.com/getsentry/sentry/pull/80528), known bug: High)
  - True: line 168 returns `monitor.config` instead of the modified `config`, so `schedule_type` stays a raw integer in the occurrence context. The behavior was moved verbatim from `mark_failed.py`, so this refactor didn't introduce it, and `test_mark_failed.py:119` already expects the integer.
- [ ] **Override containment has a dead branch and an off-by-one at the end boundary** ([cal.com-ca8330](https://github.com/calcom/cal.com/pull/8330))
  - Both claims are true (`===` on dayjs objects is never true, and `isAfter(end)` accepts a slot starting at the override end), but `buildSlots` doesn't generate such a slot in normal cases, so the effect is marginal. The F3 rewrite of this predicate should use half-open containment, which resolves both.
