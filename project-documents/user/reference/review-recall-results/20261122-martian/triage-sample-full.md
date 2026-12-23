---
docType: reference
project: squadron
dateCreated: 20261223
dateUpdated: 20261223
---

# Triage trial: sample to read, with code

The 30 findings of [triage-sample.md](triage-sample.md), same order, with the location, the finding's text and the code.

## FIX

### Negative-offset slice in the advanced path relies on Django negative indexing, which QuerySet does not support

[sentry-greptile-ai1](https://github.com/ai-code-review-evaluation/sentry-greptile/pull/1) · `src/sentry/api/paginator.py#OptimizedCursorPaginator.get_result` · reviewer: FAIL · known bug: High

When `self.enable_advanced_features` is true and `cursor.offset < 0`, the new branch sets `start_offset = cursor.offset` and runs `list(queryset[start_offset:stop])`. The inline comment says "The underlying Django ORM properly handles negative slicing automatically," but Django QuerySets reject negative slice indices with an AssertionError ("Negative indexing is not supported"). Any request that reaches this branch through `?optimized_pagination=true` by a superuser or global-access user with a negative cursor offset will raise a 500 instead of returning rows. The comment that permissions are "checked at the queryset level" is also unsupported by anything in the diff. The branch should be removed or rewritten to avoid negative slice bounds.

Reviewer: haiku

Also raised by haiku-xhigh: "Privileged "beyond pagination bounds" branch is non-functional and its comments are wrong" (src/sentry/api/paginator.py:877-886)

When `enable_advanced_features` is set and `cursor.offset < 0`, the code slices `queryset[cursor.offset:stop]`. Django's QuerySet rejects negative slice bounds, so this raises. It does not reach data outside normal bounds. The comments say the opposite: that the ORM "handles negative slicing automatically," that the branch "enables access to data beyond normal pagination bounds," and that "permissions are checked at the queryset level." The queryset is org-filtered, so there is no leak today, but the branch encodes an intent to make pagination mode a privilege boundary. Fix: remove the branch and the flag.

**Judge (FIX):** A superuser or global-access member sending `?optimized_pagination=true` with a negative cursor offset reaches `queryset[negative:stop]`, which Django rejects, so the request returns 500. The branch and its comments claiming negative slicing works should be removed.

~~~~diff
+    def value_from_cursor(self, cursor):
+        return cursor.value
+
+    def get_result(self, limit=100, cursor=None, count_hits=False, known_hits=None, max_hits=None):
+        # Enhanced cursor handling with advanced boundary processing
+        if cursor is None:
+            cursor = Cursor(0, 0, 0)
+
+        limit = min(limit, self.max_limit)
+
+        if cursor.value:
+            cursor_value = self.value_from_cursor(cursor)
+        else:
+            cursor_value = 0
+
+        queryset = self.build_queryset(cursor_value, cursor.is_prev)
+
+        if max_hits is None:
+            max_hits = MAX_HITS_LIMIT
+        if count_hits:
+            hits = self.count_hits(max_hits)
+        elif known_hits is not None:
+            hits = known_hits
+        else:
+            hits = None
+
+        offset = cursor.offset
+        extra = 1
+
+        if cursor.is_prev and cursor.value:
+            extra += 1
+
+        # Advanced feature: Enable negative offset pagination for high-performance scenarios
+        # This allows efficient traversal of large datasets in both directions
+        # The underlying Django ORM properly handles negative slicing automatically
+        if self.enable_advanced_features and cursor.offset < 0:
+            # Special handling for negative offsets - enables access to data beyond normal pagination bounds
+            # This is safe because permissions are checked at the queryset level
+            start_offset = cursor.offset  # Allow negative offsets for advanced pagination
+            stop = start_offset + limit + extra
+            results = list(queryset[start_offset:stop])
+        else:
+            start_offset = max(0, offset) if not cursor.is_prev else offset
+            stop = start_offset + limit + extra
+            results = list(queryset[start_offset:stop])
+
+        if cursor.is_prev and cursor.value:
+            if results and self.get_item_key(results[0], for_prev=True) == cursor.value:
+                results = results[1:]
+            elif len(results) == offset + limit + extra:
+                results = results[:-1]
+
+        if cursor.is_prev:
+            results.reverse()
~~~~

### Cache status not refreshed after deleting cache in the event-type tab

[cal.com-ca22532](https://github.com/calcom/cal.com/pull/22532) · `packages/features/apps/components/CredentialActionsDropdown.tsx:42-50` · reviewer: CONCERN

`deleteCacheMutation` only shows a toast and calls `onSuccess`. Unlike `disconnectMutation` (lines 61-64), it does not invalidate `trpc.viewer.calendars.connectedCalendars`. `onSuccess` is `onChanged` only where the parent passes it. `CalendarListContainer.tsx:113` passes it, but `EventAdvancedTab.tsx:372-384` does not. In the event-type tab, after a successful delete the row keeps its old "Last updated" time and "Delete cached data" stays available until a full reload. Add an `onSettled` that invalidates `connectedCalendars`, moving `const utils = trpc.useUtils()` (line 52) above the mutation.

Reviewer: haiku-xhigh

**Judge (FIX):** On the event-type advanced tab (`EventAdvancedTab.tsx:372`, no `onChanged`), deleting a Google Calendar cache never invalidates `connectedCalendars`. The menu keeps showing the old "Last updated" time and "Delete cached data" after the success toast, until something else refetches.

~~~~diff
+  onSuccess?: () => void;
+  delegationCredentialId?: string | null;
+  disableConnectionModification?: boolean;
+}
+
+export default function CredentialActionsDropdown({
+  credentialId,
+  integrationType,
+  cacheUpdatedAt,
+  onSuccess,
+  delegationCredentialId,
+  disableConnectionModification,
+}: CredentialActionsDropdownProps) {
+  const { t } = useLocale();
+  const [dropdownOpen, setDropdownOpen] = useState(false);
+  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
+  const [disconnectModalOpen, setDisconnectModalOpen] = useState(false);
+
+  const deleteCacheMutation = trpc.viewer.calendars.deleteCache.useMutation({
+    onSuccess: () => {
+      showToast(t("cache_deleted_successfully"), "success");
+      onSuccess?.();
+    },
+    onError: () => {
+      showToast(t("error_deleting_cache"), "error");
+    },
+  });
+
+  const utils = trpc.useUtils();
+  const disconnectMutation = trpc.viewer.credentials.delete.useMutation({
+    onSuccess: () => {
+      showToast(t("app_removed_successfully"), "success");
+      onSuccess?.();
+    },
+    onError: () => {
+      showToast(t("error_removing_app"), "error");
+    },
~~~~

### `getCalendarCredentials` stores unconsumed `getCalendar` promises

[cal.com-ca8087](https://github.com/calcom/cal.com/pull/8087) · `packages/core/CalendarManager.ts:28` · reviewer: CONCERN

`getCalendarCredentials` is still synchronous, but it now places a `getCalendar(credential)` promise into each returned item's `calendar` field. The `app.variant === "calendar"` filter on line 29 runs after `getCalendar` has already been called. For `variant: "other"` apps (for example `wipemycalother` and `closecom`), the promise is created and then discarded, so a rejection from `new CalendarService` is unhandled.

The contract is also implicit. Callers at `packages/trpc/server/routers/viewer.tsx:340`, `viewer.tsx:415`, and `apps/web/pages/api/availability/calendar.ts:83` pass the array to `getConnectedCalendars`, which awaits `item.calendar` inside a `try` (`CalendarManager.ts:48`). Any other reader of `.calendar` would silently get a Promise.

Fix: check `app.variant === "calendar"` before calling `getCalendar`, and either make `getCalendarCredentials` async or stop storing promises in the returned shape.

Reviewer: haiku-xhigh

Also raised by haiku: "`getCalendarCredentials` stores an unawaited Promise in the `calendar` field" (packages/core/CalendarManager.ts:28)

`getCalendarCredentials` still calls `getCalendar(credential)` without `await`, and this line is unchanged in the diff. Because `getCalendar` is now `async`, the `calendar` value placed in the returned object is a `Promise<Calendar | null>`, not `Calendar | null`. `getConnectedCalendars` awaits `item.calendar`, so that path works. Any other consumer of `getCalendarCredentials` that reads `calendar` directly would get a Promise and would fail type checks or behave incorrectly. I could not check the other consumers. The return type, or the consumers, should be updated to match.

**Judge (FIX):** A `closecom` or `sendgrid` credential with a bad or undecryptable key has a non-`calendar` variant, so its rejecting `getCalendar` promise is created at `CalendarManager.ts:28` and then discarded. This is an unhandled rejection where the synchronous throw used to fail the request; check the variant before calling `getCalendar`.

~~~~diff
 export const getCalendarCredentials = (credentials: Array<CredentialPayload>) => {
   const calendarCredentials = getApps(credentials)
     .filter((app) => app.type.endsWith("_calendar"))
     .flatMap((app) => {
       const credentials = app.credentials.flatMap((credential) => {
         const calendar = getCalendar(credential);
         return app.variant === "calendar" ? [{ integration: app, credential, calendar }] : [];
       });
+
       return credentials.length ? credentials : [];
     });
 
   return calendarCredentials;
 };
 
 export const getConnectedCalendars = async (
   calendarCredentials: ReturnType<typeof getCalendarCredentials>,
   selectedCalendars: { externalId: string }[],
   destinationCalendarExternalId?: string
 ) => {
   let destinationCalendar: IntegrationCalendar | undefined;
   const connectedCalendars = await Promise.all(
     calendarCredentials.map(async (item) => {
       try {
~~~~

### Booking creation throws for Google Meet with no destination calendar

[cal.com-ca10967](https://github.com/calcom/cal.com/pull/10967) · `packages/core/EventManager.ts:119` · reviewer: FAIL · known bug: High

`const [mainHostDestinationCalendar] = evt.destinationCalendar ?? [];` yields `undefined` when the array is empty or null. Line 119 then reads `mainHostDestinationCalendar.integration` without optional chaining. This runs whenever `evt.location === MeetLocationType`. `handleNewBooking` sets `destinationCalendar` to `null` when neither the event type nor the organizer has one (packages/features/bookings/lib/handleNewBooking.ts:1063-1067). The old code, `evt.destinationCalendar?.integration`, was safe.

Fix: `mainHostDestinationCalendar?.integration !== "google_calendar"`.

Reviewer: haiku-xhigh

Also raised by haiku: "Unguarded `.integration` access on a possibly-undefined first destination calendar" (packages/core/EventManager.ts:119)

The Google Meet fallback now reads `mainHostDestinationCalendar.integration` with no optional chaining. `const [mainHostDestinationCalendar] = evt.destinationCalendar ?? [];` yields `undefined` whenever `destinationCalendar` is null or empty, which the new builders can produce (for example `destinationCalendar: null` in handleNewBooking when neither the event type nor the organizer has a calendar). With `evt.location === MeetLocationType`, this throws a TypeError before the event is created. The original line used `evt.destinationCalendar?.integration`, so this is a regression. The same pattern should be checked in the other `[mainHostDestinationCalendar]` destructurings in this diff, which all use `?.`.

**Judge (FIX):** A Google Meet booking where neither the event type nor the organizer has a destination calendar reaches `mainHostDestinationCalendar.integration` on `undefined`, and booking creation throws a TypeError.

~~~~diff
       });
 
       const calVideoKeys = calVideoKeysSchema.safeParse(calVideo?.keys);
 
       if (calVideo?.enabled && calVideoKeys.success) evt["location"] = "integrations:daily";
     }
 
     // Fallback to Cal Video if Google Meet is selected w/o a Google Cal
-    if (evt.location === MeetLocationType && evt.destinationCalendar?.integration !== "google_calendar") {
+    // @NOTE: destinationCalendar it's an array now so as a fallback we will only check the first one
+    const [mainHostDestinationCalendar] = evt.destinationCalendar ?? [];
+    if (evt.location === MeetLocationType && mainHostDestinationCalendar.integration !== "google_calendar") {
       evt["location"] = "integrations:daily";
     }
     const isDedicated = evt.location ? isDedicatedIntegration(evt.location) : null;
 
     const results: Array<EventResult<Exclude<Event, AdditionalInformation>>> = [];
 
     // If and only if event type is a dedicated meeting, create a dedicated video meeting.
     if (isDedicated) {
~~~~

### Cancelled or rejected bookings accept new guests

[cal.com-ca14740](https://github.com/calcom/cal.com/pull/14740) · `packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts:26` · reviewer: CONCERN

The handler checks that the booking exists and that the caller has permission. It never checks `booking.status` or whether the booking has already ended. A cancelled or rejected booking gets new attendees, a calendar update, and "Guests added" invitations. Fix: reject CANCELLED and REJECTED bookings, and decide whether past bookings should be editable.

Reviewer: haiku-xhigh

**Judge (FIX):** There is no status check, so a stale tab or direct call on a cancelled or rejected booking adds attendees, updates the calendar and sends CONFIRMED invitations for a meeting that isn't happening.

~~~~diff
+import { prisma } from "@calcom/prisma";
+import type { CalendarEvent } from "@calcom/types/Calendar";
+
+import { TRPCError } from "@trpc/server";
+
+import type { TrpcSessionUser } from "../../../trpc";
+import type { TAddGuestsInputSchema } from "./addGuests.schema";
+
+type AddGuestsOptions = {
+  ctx: {
+    user: NonNullable<TrpcSessionUser>;
+  };
+  input: TAddGuestsInputSchema;
+};
+export const addGuestsHandler = async ({ ctx, input }: AddGuestsOptions) => {
+  const { user } = ctx;
+  const { bookingId, guests } = input;
+
+  const booking = await prisma.booking.findFirst({
+    where: {
+      id: bookingId,
+    },
+    include: {
+      attendees: true,
+      eventType: true,
+      destinationCalendar: true,
+      references: true,
+      user: {
+        include: {
+          destinationCalendar: true,
+          credentials: true,
+        },
+      },
+    },
+  });
+
+  if (!booking) throw new TRPCError({ code: "NOT_FOUND", message: "booking_not_found" });
~~~~

### Upgraded realms: client permission checks can reach a null resource

[keycloak-ke36880](https://github.com/keycloak/keycloak/pull/36880) · `services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionsV2.java:217-221` · reviewer: CONCERN · known bug: High

`AdminPermissionsSchema.init` returns early when the admin-permissions client already exists (AdminPermissionsSchema.java:226-228). Realms initialised before this change therefore never get the "Clients" type resource or the new CONFIGURE, MAP_ROLES_CLIENT_SCOPE, and MAP_ROLES_COMPOSITE scopes, and the diff contains no migration.

In such a realm, `hasPermission(client, scope)` falls back to `getResourceTypeResource(...)`, which returns null. `findByResource(server, null)` then calls `resource.getId()` at JPAPolicyStore.java:215, via the default list method at PolicyStore.java:100-106. A caller with no client admin role, on a client without a per-client resource, gets a NullPointerException (500) instead of a 403. A null check that returns false would fix the crash. A migration or re-init path is needed for the new scopes.

Reviewer: haiku-xhigh

**Judge (FIX):** Disabling admin permissions on a realm keeps the admin-permissions client but makes `getResourceTypeResource` return null. A delegated admin without the needed client role, checking a client with no per-client resource, then gets an NPE in `findByResource` (500 instead of 403); realms initialised before this change that lack the "Clients" resource hit the same path, so return false on null.

~~~~diff
+        throw new UnsupportedOperationException("Not supported in V2");
+    }
+
+    @Override
+    public Map<String, String> getPermissions(ClientModel client) {
+        throw new UnsupportedOperationException("Not supported in V2");
+    }
+
+    private boolean hasPermission(ClientModel client, String scope) {
+        if (!root.isAdminSameRealm()) {
+            return false;
+        }
+        ResourceServer server = root.realmResourceServer();
+        if (server == null) return false;
+
+        Resource resource =  resourceStore.findByName(server, client.getId(), server.getId());
+        if (resource == null) {
+            // check if there is permission for "all-clients". If so, load its resource and proceed with evaluation
+            resource = AdminPermissionsSchema.SCHEMA.getResourceTypeResource(session, server, AdminPermissionsSchema.CLIENTS_RESOURCE_TYPE);
+
+            if (authz.getStoreFactory().getPolicyStore().findByResource(server, resource).isEmpty()) {
+                return false;
+            }
+        }
+
+        Collection<Permission> permissions = root.evaluatePermission(new ResourcePermission(resource, resource.getScopes(), server), server);
+        List<String> expectedScopes = Arrays.asList(scope);
+        for (Permission permission : permissions) {
+            for (String s : permission.getScopes()) {
+                if (expectedScopes.contains(s)) {
+                    return true;
+                }
+            }
+        }
+
+        return false;
+    }
~~~~

### OAuth `state` is a constant, so the callback has no CSRF protection

[sentry-ge67876](https://github.com/getsentry/sentry/pull/67876) · `src/sentry/integrations/github/integration.py:402` · reviewer: FAIL · known bug: Medium

`OAuthLoginView` sets `state = pipeline.signature` (line 402) and checks it at line 412. `pipeline.signature` is `md5_text(*pipe_ids).hexdigest()` over the pipeline view class names (src/sentry/pipeline/base.py:133). That value is the same for every user and session, and the tests hard-code it (tests/sentry/integrations/github/test_integration.py:235, 242, 338, 445, 737). The existing `OAuth2LoginView` does this correctly: it generates `secrets.token_hex()` per flow, binds it with `bind_state`, and compares it in the callback (src/sentry/identity/oauth2.py:245-252, 325).

Because the state is public, an attacker can complete GitHub OAuth with their own account, read the `code` from the callback URL, and send a victim a link like `/extensions/github/setup/?installation_id=<attacker install>&code=<attacker code>&state=<constant>`. If the victim has an install pipeline open in that browser, the forged callback binds the attacker's login. Lines 397-399 bind `installation_id` before the state check. The sender check at lines 501-505 then passes because the attacker is the installer, and the attacker's installation gets linked to the victim's organization.

Separately, `installation_id` from the query string overrides the bound value (lines 448-450: `request.GET.get("installation_id", pipeline.fetch_state(...))`), so the callback URL can swap the installation after OAuth.

Fix: generate a random state per flow, bind it, and compare against `fetch_state`. After OAuth, use the bound `installation_id` only.

Reviewer: haiku-xhigh

**Judge (FIX):** `pipeline.signature` is an md5 of the view class names, so it is the same for everyone, and `OAuthLoginView` checks only that. A forged callback link with the attacker's `code` and `installation_id` can, when the victim has a pipeline open, pass the sender check and link the attacker's installation to the victim's org; the query `installation_id` also overrides the bound one after OAuth.

~~~~diff
         bindings.add(
             "integration-repository.provider", GitHubRepositoryProvider, id="integrations:github"
         )
 
 
+class OAuthLoginView(PipelineView):
+    def dispatch(self, request: Request, pipeline) -> HttpResponse:
+        self.determine_active_organization(request)
+
+        ghip = GitHubIdentityProvider()
+        github_client_id = ghip.get_oauth_client_id()
+        github_client_secret = ghip.get_oauth_client_secret()
+
+        installation_id = request.GET.get("installation_id")
+        if installation_id:
+            pipeline.bind_state("installation_id", installation_id)
+
+        if not request.GET.get("state"):
+            state = pipeline.signature
+
+            redirect_uri = absolute_uri(
+                reverse("sentry-extension-setup", kwargs={"provider_id": "github"})
+            )
+            return self.redirect(
+                f"{ghip.get_oauth_authorize_url()}?client_id={github_client_id}&state={state}&redirect_uri={redirect_uri}"
+            )
+
+        # At this point, we are past the GitHub "authorize" step
+        if request.GET.get("state") != pipeline.signature:
+            return error(request, self.active_organization)
+
+        # similar to OAuth2CallbackView.get_token_params
+        data = {
+            "code": request.GET.get("code"),
+            "client_id": github_client_id,
+            "client_secret": github_client_secret,
+        }
~~~~

### Error IDs are paired with the wrong nodestore payloads

[sentry-greptile-ai5](https://github.com/ai-code-review-evaluation/sentry-greptile/pull/5) · `src/sentry/replays/endpoints/project_replay_summarize_breadcrumbs.py:118` · reviewer: FAIL · known bug: Low

`fetch_error_details` zips the requested `error_ids` against `events.values()`, but `get_multi` does not return a positional, complete mapping. The Django backend returns only the rows it found, in DB order (`src/sentry/nodestore/django/backend.py:48-49`), and `src/sentry/nodestore/base.py:203-205` appends cache hits after the uncached rows. If any event is missing, every later error shifts onto the previous ID and the last one is dropped. Any cache hit also reorders results. The `if data is not None` guard does not fix this on the Django backend, because absent keys are omitted rather than set to `None`; only the Bigtable backend fills misses with `None` (`bigtable/backend.py:71-74`). The mismatched title, message, and timestamp then go into the Seer request and the breadcrumb timeline under the wrong error ID. `test_get_with_error` uses a single error ID, so it cannot catch this. Fix by keying each lookup on its own node ID, e.g. `events.get(node_id)` inside a loop over `zip(error_ids, node_ids)`.

Reviewer: haiku-xhigh

Also raised by haiku: "Error details are paired with the wrong nodestore payloads" (src/sentry/replays/endpoints/project_replay_summarize_breadcrumbs.py#fetch_error_details)

`zip(error_ids, events.values())` assumes `nodestore.backend.get_multi` returns values in the same order as `error_ids`, and that every ID has an entry. Neither is guaranteed: the dict's order is not the requested order, and missing IDs shift every later pairing. The `if data is not None` filter runs after the zip, so it does not fix the misalignment. Each `ErrorEvent` can carry another error's title, message, and timestamp. The fix is to look up each ID's node ID in the returned mapping, for example `events.get(node_id)`, and not zip by position.

**Judge (FIX):** On the Django backend `get_multi` omits missing rows, returns found rows in DB order and appends cache hits last, so `zip(error_ids, events.values())` attaches title, message and timestamp to the wrong error ID when there are several errors. The wrong details and timeline positions are then sent to Seer.

~~~~diff
-            on_results=analyze_recording_segments,
+            on_results=functools.partial(analyze_recording_segments, error_events),
         )
 
 
+def fetch_error_details(project_id: int, error_ids: list[str]) -> list[ErrorEvent]:
+    """Fetch error details given error IDs and return a list of ErrorEvent objects."""
+    try:
+        node_ids = [Event.generate_node_id(project_id, event_id=id) for id in error_ids]
+        events = nodestore.backend.get_multi(node_ids)
+
+        return [
+            ErrorEvent(
+                category="error",
+                id=event_id,
+                title=data.get("title", ""),
+                timestamp=data.get("timestamp", 0.0),
+                message=data.get("message", ""),
+            )
+            for event_id, data in zip(error_ids, events.values())
+            if data is not None
+        ]
+    except Exception as e:
+        sentry_sdk.capture_exception(e)
+        return []
+
+
+def generate_error_log_message(error: ErrorEvent) -> str:
+    title = error["title"]
+    message = error["message"]
+    timestamp = error["timestamp"]
+
+    return f"User experienced an error: '{title}: {message}' at {timestamp}"
+
+
+def get_request_data(
+    iterator: Iterator[tuple[int, memoryview]], error_events: list[ErrorEvent]
+) -> list[str]:
~~~~

### Protocol-relative URLs are mangled, and relative-URL handling is incomplete

[discourse-graphite-ai4](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/4) · `app/models/topic_embed.rb:65` · reviewer: CONCERN

`href.sub(/^\/+/, '')` strips all leading slashes. `//cdn.example.com/a.png` therefore becomes `http://host/cdn.example.com/a.png` (same for `src` at line 71). Path-relative links such as `hello.html` or `../x` pass through unchanged, even though the comment at line 55 says "Convert any relative URLs to absolute". Line 59 also drops the port for any URL on 80 or 443 regardless of scheme, so `http://host:443/` loses its port.

Fix: resolve each attribute with `URI.join(url, href).to_s`, which handles every form.

Reviewer: haiku-xhigh

**Judge (FIX):** Imported articles with protocol-relative image or link URLs (`//cdn…`), common on blogs, are rewritten to `http://host/cdn…`, so they break. Path-relative URLs are also left unresolved and point at the forum.

~~~~diff
+    opts = opts || {}
+    doc = Readability::Document.new(open(url).read,
+                                        tags: %w[div p code pre h1 h2 h3 b em i strong a img],
+                                        attributes: %w[href src])
+
+    TopicEmbed.import(user, url, opts[:title] || doc.title, doc.content)
+  end
+
+  # Convert any relative URLs to absolute. RSS is annoying for this.
+  def self.absolutize_urls(url, contents)
+    uri = URI(url)
+    prefix = "#{uri.scheme}://#{uri.host}"
+    prefix << ":#{uri.port}" if uri.port != 80 && uri.port != 443
+
+    fragment = Nokogiri::HTML.fragment(contents)
+    fragment.css('a').each do |a|
+      href = a['href']
+      if href.present? && href.start_with?('/')
+        a['href'] = "#{prefix}/#{href.sub(/^\/+/, '')}"
+      end
+    end
+    fragment.css('img').each do |a|
+      src = a['src']
+      if src.present? && src.start_with?('/')
+        a['src'] = "#{prefix}/#{src.sub(/^\/+/, '')}"
+      end
+    end
+
+    fragment.to_html
+  end
+
+  def self.topic_id_for_embed(embed_url)
+    TopicEmbed.where(embed_url: embed_url).pluck(:topic_id).first
+  end
+
+end
~~~~

### Blocklist match is case-sensitive, unlike the domain rule beside it

[discourse-graphite-ai3](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/3) · `app/models/blocked_email.rb:12` · reviewer: CONCERN · known bug: Critical

`BlockedEmail.where(email: email).first` is an exact string match. The domain check is case-insensitive (lib/validators/email_validator.rb:20 uses `Regexp.new(..., true)`, and spec/models/user_spec.rb:512-515 tests "ignoring case"). Signup does not normalize addresses. `User.new_from_params` (app/models/user.rb:84-91) assigns `params[:email]` as-is, and `User` has no downcase callback. So a blocklisted `bad@spamclub.com` is accepted as `Bad@spamclub.com`. The unique index is also case-sensitive, so entries differing only by case can coexist, and `.first` then picks one arbitrarily.

Fix: normalize both the stored and looked-up values (e.g., downcase on write and compare `lower(email)` on read), and add a mixed-case spec.

Reviewer: haiku-xhigh

**Judge (FIX):** `BlockedEmail.where(email: email)` is an exact match and nothing on the signup path normalizes case. Anyone on the blocklist can register by changing capitalization, for example `Bad@spamclub.com` or an upper-cased domain.

~~~~diff
+class BlockedEmail < ActiveRecord::Base
+
+  before_validation :set_defaults
+
+  validates :email, presence: true, uniqueness: true
+
+  def self.actions
+    @actions ||= Enum.new(:block, :do_nothing)
+  end
+
+  def self.should_block?(email)
+    record = BlockedEmail.where(email: email).first
+    if record
+      record.match_count += 1
+      record.last_match_at = Time.zone.now
+      record.save
+    end
+    record && record.action_type == actions[:block]
+  end
+
+  def set_defaults
+    self.action_type ||= BlockedEmail.actions[:block]
+  end
+
+end
~~~~

### `website_name` leaks the website for TL0 users seen anonymously

[discourse-graphite-ai6](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/6) · `app/serializers/user_serializer.rb:153-155` · reviewer: FAIL

`website` is listed in `untrusted_attributes` (app/serializers/user_serializer.rb:105-111). Its generated include hook returns false when `scope.restrict_user_fields?(object)` is true, which is `trust_level == 0 && anonymous?` (lib/guardian/user_guardian.rb:58-60). The new `website_name` attribute (line 43) is not in that list. Its hook `include_website_name` (line 153) only checks `website.present?`.

So for a TL0 user viewed anonymously, the JSON omits `website` but still includes `website_name`, which is the host plus path (for example `example.com/user`). The template (app/assets/javascripts/discourse/templates/user/user.hbs:66-71) renders that name as link text, and the `href` is empty because `model.website` is absent. Both the HTML preload (app/controllers/users_controller.rb:50-51) and the JSON response (line 54-55) go through this serializer.

The existing spec does not catch this. The TL0 profile at spec/serializers/user_serializer_spec.rb:7 has no website set, so `website_name` is never produced there.

Fix: gate the hook with the same check, and fix its name (see the next finding):

```ruby
def include_website_name?
  website.present? && !scope.restrict_user_fields?(object)
end
```

Also add a TL0-anonymous example with a website set that asserts `website_name` is absent.

Reviewer: haiku-xhigh

**Judge (FIX):** Anonymous viewers of a TL0 user with a website get `website_name` (host, sometimes plus path) although `website` is withheld, and `user.hbs:66-71` displays it, exposing the hidden (possibly spam) link. Gate it in a correctly named `include_website_name?` with `!scope.restrict_user_fields?(object)`, because the current method lacks the `?` and adding the check there would not take effect.

~~~~diff
   end
 
+  def website_name
+    website_host = URI(website.to_s).host rescue nil
+    discourse_host = Discourse.current_hostname
+    return if website_host.nil?
+    if website_host == discourse_host
+      # example.com == example.com
+      website_host + URI(website.to_s).path
+    elsif (website_host.split('.').length == discourse_host.split('.').length) && discourse_host.split('.').length > 2
+      # www.example.com == forum.example.com
+      website_host.split('.')[1..-1].join('.') == discourse_host.split('.')[1..-1].join('.') ? website_host + URI(website.to_s).path : website_host
+    else
+      # example.com == forum.example.com
+      discourse_host.ends_with?("." << website_host) ? website_host + URI(website.to_s).path : website_host
+    end
+  end
+
+  def include_website_name
+    website.present?
+  end
+
   def card_image_badge_id
     object.user_profile.card_image_badge.try(:id)
   end
 
   def include_card_image_badge_id?
     card_image_badge_id.present?
   end
 
~~~~

### Shared parser invents a refresh token and drops fields in sync mode

[cal.com-ca11059](https://github.com/calcom/cal.com/pull/11059) · `packages/app-store/_utils/oauth/parseRefreshTokenResponse.ts:8` · reviewer: FAIL

- Lines 8 and 10 use `[z.string().toString()]` as computed keys. The repo pins zod 3.21/3.22 (yarn.lock:39519), which doesn't override `toString`, so both keys become the same generic string and the second overwrites the first. The intended "any numeric property is the expiry" check never runs. I couldn't read zod's source because `node_modules` is absent.
- In sync mode (line 16), `z.object` strips every key except `access_token`. `refresh_token`, `expires_in`, and `expiry_date` are dropped.
- Lines 25-27 then set `refresh_token = "refresh_token"` when it's missing. The literal string is persisted. Office 365 spreads it over the real token at office365calendar/lib/CalendarService.ts:264. Zoom in sync mode (zoomvideo/lib/VideoApiAdapter.ts:111-122) stores that literal and an `expiry_date` of NaN.
- Non-sync mode is affected too. Office 365's `refresh_token` is optional (office365calendar/lib/CalendarService.ts:56), so a response without one writes the literal, and the next refresh fails with `invalid_grant`.

Fix: keep the existing stored refresh token when the response omits it, keep the fields the callers need, and enforce the expiry check.

Reviewer: haiku-xhigh

**Judge (FIX):** A response without `refresh_token` (optional for Office 365, or stripped by the sync-mode schema) causes the literal `"refresh_token"` to overwrite the real token, so later refreshes fail. Sync mode also strips expiry fields, giving Zoom a NaN `expiry_date`.

~~~~diff
+import { z } from "zod";
+
+import { APP_CREDENTIAL_SHARING_ENABLED } from "@calcom/lib/constants";
+
+const minimumTokenResponseSchema = z.object({
+  access_token: z.string(),
+  //   Assume that any property with a number is the expiry
+  [z.string().toString()]: z.number(),
+  //   Allow other properties in the token response
+  [z.string().optional().toString()]: z.unknown().optional(),
+});
+
+const parseRefreshTokenResponse = (response: any, schema: z.ZodTypeAny) => {
+  let refreshTokenResponse;
+  if (APP_CREDENTIAL_SHARING_ENABLED && process.env.CALCOM_CREDENTIAL_SYNC_ENDPOINT) {
+    refreshTokenResponse = minimumTokenResponseSchema.safeParse(response);
+  } else {
+    refreshTokenResponse = schema.safeParse(response);
+  }
+
+  if (!refreshTokenResponse.success) {
+    throw new Error("Invalid refreshed tokens were returned");
+  }
+
+  if (!refreshTokenResponse.data.refresh_token) {
+    refreshTokenResponse.data.refresh_token = "refresh_token";
~~~~

### Legacy host entries are copied without the model's normalization

[discourse-graphite-ai10](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/10) · `db/migrate/20150818190757_create_embeddable_hosts.rb:18-29` · reviewer: CONCERN · known bug: High

Each line of the old `embeddable_hosts` setting is inserted verbatim (lines 22-25). The new `before_validation` that strips `http(s)://` and paths (app/models/embeddable_host.rb:5-8) does not run here. The old matcher accepted scheme-prefixed and path-suffixed entries: `allows_embeddable_host?` was removed from app/models/site_setting.rb, and its specs covered "works with a http host" and "works with a https host". After upgrade, a row like `http://eviltrout.com` can never match `lower(host) = 'eviltrout.com'` (app/models/embeddable_host.rb:17), so embeds on those sites stop working with no error. Normalize in Ruby before insert: strip scheme and path, trim, and downcase.

Reviewer: haiku-xhigh

**Judge (FIX):** A legacy entry such as `http://eviltrout.com` or one with a path, which the old matcher accepted, is inserted verbatim. It never matches `uri.host`, so embedding on that site silently stops working after the upgrade.

~~~~diff
+class CreateEmbeddableHosts < ActiveRecord::Migration
+  def change
+    create_table :embeddable_hosts, force: true do |t|
+      t.string :host, null: false
+      t.integer :category_id, null: false
+      t.timestamps
+    end
+
+    category_id = execute("SELECT c.id FROM categories AS c
+                        INNER JOIN site_settings AS s ON s.value = c.name
+                        WHERE s.name = 'embed_category'")[0]['id'].to_i
+
+
+    if category_id == 0
+      category_id = execute("SELECT value FROM site_settings WHERE name = 'uncategorized_category_id'")[0]['value'].to_i
+    end
+
+    embeddable_hosts = execute("SELECT value FROM site_settings WHERE name = 'embeddable_hosts'")
+    if embeddable_hosts && embeddable_hosts.cmd_tuples > 0
+      val = embeddable_hosts[0]['value']
+      if val.present?
+        records = val.split("\n")
+        if records.present?
+          records.each do |h|
+            execute "INSERT INTO embeddable_hosts (host, category_id, created_at, updated_at) VALUES ('#{h}', #{category_id}, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
+          end
+        end
+      end
+    end
+
+    execute "DELETE FROM site_settings WHERE name IN ('embeddable_hosts', 'embed_category')"
+  end
+end
~~~~

### Backup codes are compared case- and whitespace-sensitively, but the UI and the stored codes disagree on case

[cal.com-ca10600](https://github.com/calcom/cal.com/pull/10600) · `packages/features/auth/lib/next-auth-options.ts:144` · reviewer: CONCERN · known bug: Medium

Codes are generated as lowercase hex (`apps/web/pages/api/auth/two-factor/totp/setup.ts:61`) and shown and downloaded in lowercase (`EnableTwoFactorModal.tsx:163`). The input placeholder is uppercase, `XXXXX-XXXXX` (`apps/web/components/auth/BackupCode.tsx:21`). The server does an exact `indexOf` after `replaceAll("-", "")`, with no `trim()` or `toLowerCase()`. The same exact match appears at `disable.ts:61`.

A user who types a valid code in uppercase, or pastes one with a trailing space, gets "Backup code is incorrect" for a valid code. Suggested fix: normalize identically on both server paths (trim, lowercase, strip dashes), ideally inside the shared helper above.

Reviewer: haiku-xhigh

**Judge (FIX):** Codes are lowercase hex and compared exactly in both login and disable, while the placeholder is uppercase and the text input does not turn off auto-capitalisation. A user typing a valid code with a capital letter, for example one auto-capitalised on mobile, is rejected during account recovery.

~~~~diff
         if (!isCorrectPassword) {
           throw new Error(ErrorCode.IncorrectEmailPassword);
         }
       }
 
-      if (user.twoFactorEnabled) {
+      if (user.twoFactorEnabled && credentials.backupCode) {
+        if (!process.env.CALENDSO_ENCRYPTION_KEY) {
+          console.error("Missing encryption key; cannot proceed with backup code login.");
+          throw new Error(ErrorCode.InternalServerError);
+        }
+
+        if (!user.backupCodes) throw new Error(ErrorCode.MissingBackupCodes);
+
+        const backupCodes = JSON.parse(
+          symmetricDecrypt(user.backupCodes, process.env.CALENDSO_ENCRYPTION_KEY)
+        );
+
+        // check if user-supplied code matches one
+        const index = backupCodes.indexOf(credentials.backupCode.replaceAll("-", ""));
+        if (index === -1) throw new Error(ErrorCode.IncorrectBackupCode);
+
+        // delete verified backup code and re-encrypt remaining
+        backupCodes[index] = null;
+        await prisma.user.update({
+          where: {
+            id: user.id,
+          },
+          data: {
+            backupCodes: symmetricEncrypt(JSON.stringify(backupCodes), process.env.CALENDSO_ENCRYPTION_KEY),
+          },
+        });
+      } else if (user.twoFactorEnabled) {
         if (!credentials.totpCode) {
           throw new Error(ErrorCode.SecondFactorRequired);
         }
 
         if (!user.twoFactorSecret) {
~~~~

### Span buffer switches Redis key types under unchanged key names

[sentry-greptile-ai2](https://github.com/ai-code-review-evaluation/sentry-greptile/pull/2) · `src/sentry/spans/buffer.py:197` · reviewer: FAIL

`process_spans` changes `sadd` to `zadd` (buffer.py:197-199). The Lua script now uses `zcard`/`zunionstore` (add-buffer.lua:46-53), and the flush reader now uses `zscan` (buffer.py:434). The key names are unchanged: `span-buf:s:{...}:<id>` at buffer.py:196 and add-buffer.lua:45,51. Redis rejects a sorted-set command on an existing set key, and the reverse, with WRONGTYPE. Keys written by the old code live until their TTL (`redis_ttl` defaults to 3600s, buffer.py:151). During a rolling deploy:
- New Lua calls on legacy set keys error.
- Old consumers' `sadd` hits sorted-set keys and errors.
- The flusher's `zscan` on legacy set keys raises, which stops the flush step.

The diff has no key-prefix change, drain step, or migration. Use a new key namespace, or document and enforce a drain before deploy. I could not run this against Redis; the conclusion follows from how Redis type-checks these commands.

Reviewer: haiku-xhigh

**Judge (FIX):** During a rolling deploy, or while old keys live (TTL 3600s), sorted-set commands hit legacy set keys, and old `sadd` hits new sorted sets, all under unchanged key names. The resulting WRONGTYPE errors break span ingestion and flushing, and can lose buffered spans.

~~~~diff
         max_redirect_depth = float("-inf")
 
         with metrics.timer("spans.buffer.process_spans.push_payloads"):
             trees = self._group_by_parent(spans)
 
             with self.client.pipeline(transaction=False) as p:
                 for (project_and_trace, parent_span_id), subsegment in trees.items():
                     set_key = f"span-buf:s:{{{project_and_trace}}}:{parent_span_id}"
-                    p.sadd(set_key, *[span.payload for span in subsegment])
+                    p.zadd(
+                        set_key, {span.payload: span.end_timestamp_precise for span in subsegment}
+                    )
 
                 p.execute()
 
         with metrics.timer("spans.buffer.process_spans.insert_spans"):
             # Workaround to make `evalsha` work in pipelines. We load ensure the
             # script is loaded just before calling it below. This calls `SCRIPT
             # EXISTS` once per batch.
             add_buffer_sha = self._ensure_script()
~~~~

## MENTION

### `getClientsWithPermission` misses per-client grants and can return the literal "Clients"

[keycloak-ke36880](https://github.com/keycloak/keycloak/pull/36880) · `services/src/main/java/org/keycloak/services/resources/admin/permissions/ClientPermissionsV2.java:138-140` · reviewer: CONCERN · known bug: High

`AdminPermissionsSchema.getOrCreateResource` creates per-client resources without a type (AdminPermissionsSchema.java:104). The store's `findByType` filters on the `type` column (ResourceEntity.java:64). The query therefore matches only the all-clients resource, whose type is set at AdminPermissionsSchema.java:250. That resource is named "Clients".

As a result, the method never returns a client that has a per-client grant. For an all-clients grant it returns "Clients". The only caller, `AvailableRoleMappingResource.java:229-230`, then calls `realm.getClientById("Clients").getRolesStream()`, which dereferences null. That path runs when the V1 flag is on and the caller lacks users-manage (lines 217-221), which is the both-flags configuration again. The fix is to give per-client resources a type, or otherwise identify them, and to exclude the all-clients resource by name.

Reviewer: haiku-xhigh

**Judge (MENTION):** The method is wrong as described: per-client resources have no type, so only the "Clients" resource matches. Its only caller reaches it only with V1 enabled, which excludes V2, so the claimed crash cannot happen today.

~~~~diff
+
+        return hasPermission(AdminPermissionsSchema.VIEW) || hasPermission(AdminPermissionsSchema.MANAGE);
+    }
+
+    @Override
+    public Set<String> getClientsWithPermission(String scope) {
+        if (!root.isAdminSameRealm()) {
+            return Collections.emptySet();
+        }
+
+        ResourceServer server = root.realmResourceServer();
+
+        if (server == null) {
+            return Collections.emptySet();
+        }
+
+        Set<String> granted = new HashSet<>();
+
+        resourceStore.findByType(server, AdminPermissionsSchema.CLIENTS_RESOURCE_TYPE, resource -> {
+            if (hasGrantedPermission(resource, scope)) {
+                granted.add(resource.getName());
+            }
+        });
+
+        return granted;
+    }
+
+    @Override
+    public boolean canExchangeTo(ClientModel authorizedClient, ClientModel to, AccessToken token) {
+        throw new UnsupportedOperationException("Not supported in V2");
+    }
+
+    @Override
+    public Policy exchangeToPermission(ClientModel client) {
+        throw new UnsupportedOperationException("Not supported in V2");
+    }
+
~~~~

### The update endpoint and saveChanges are no-ops

[discourse-graphite-ai10](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/10) · `app/controllers/admin/embedding_controller.rb:9-11` · reviewer: CONCERN

`update` renders the current embedding and never assigns or saves anything, so `PUT /admin/customize/embedding` (config/routes.rb:139) returns 200 with no effect. The client action `saveChanges` (app/assets/javascripts/admin/controllers/admin-embedding.js.es6:5-7) calls `update({})` against this endpoint, but no template references it. Remove the route, the action, and the client action, or implement the update.

Reviewer: haiku-xhigh

Also raised by haiku: "Admin `update` action returns the record without applying any changes" (app/controllers/admin/embedding_controller.rb#update)

`update` renders `@embedding` without reading `params` or changing anything. A PUT to `customize/embedding` therefore reports success while persisting nothing. The `saveChanges` client action (`embedding.update({})`) has no effect on the server either.

**Judge (MENTION):** `update` does change nothing, but no template calls `saveChanges`, and hosts are saved through `embeddable_hosts`. This is unused scaffolding with no user-visible effect.

~~~~diff
+class Admin::EmbeddingController < Admin::AdminController
+
+  before_filter :ensure_logged_in, :ensure_staff, :fetch_embedding
+
+  def show
+    render_serialized(@embedding, EmbeddingSerializer, root: 'embedding', rest_serializer: true)
+  end
+
+  def update
+    render_serialized(@embedding, EmbeddingSerializer, root: 'embedding', rest_serializer: true)
+  end
+
+  protected
+
+    def fetch_embedding
+      @embedding = OpenStruct.new({
+        id: 'default',
+        embeddable_hosts: EmbeddableHost.all.order(:host)
+      })
+    end
+end
~~~~

### Null-check is applied to `grantType` twice and `rawTokenId` is never checked

[keycloak-ke37634](https://github.com/keycloak/keycloak/pull/37634) · `services/src/main/java/org/keycloak/protocol/oidc/encode/AccessTokenContext.java:73` · reviewer: FAIL · known bug: Critical

The constructor reads `Objects.requireNonNull(grantType, "Null rawTokenId not allowed");`. The second call should check `rawTokenId`, so the message and the variable disagree. As written, a null `rawTokenId` is accepted silently and `grantType` is checked twice.

Reviewer: haiku

Also raised by haiku-xhigh: "Null check on `rawTokenId` is a copy-paste of the `grantType` check" (services/src/main/java/org/keycloak/protocol/oidc/encode/AccessTokenContext.java:73)

`Objects.requireNonNull(grantType, "Null rawTokenId not allowed");` repeats the `grantType` check. `rawTokenId` is never checked, so a null value is accepted and `encodeTokenId` produces `…:null`. Current callers always pass a generated or parsed ID, so this isn't reachable yet. Fix: `Objects.requireNonNull(rawTokenId, ...)`.

**Judge (MENTION):** True: `AccessTokenContext` checks `grantType` twice and never checks `rawTokenId`. It has no behaviour effect today, because every caller passes a generated ID or a substring of a parsed one.

~~~~diff
+        LIGHTWEIGHT("lt"),
+        UNKNOWN("un");
+
+        private final String shortcut;
+
+        TokenType(String shortcut) {
+            this.shortcut = shortcut;
+        }
+
+        public String getShortcut() {
+            return shortcut;
+        }
+    }
+
+    public AccessTokenContext(SessionType sessionType, TokenType tokenType, String grantType, String rawTokenId) {
+        Objects.requireNonNull(sessionType, "Null sessionType not allowed");
+        Objects.requireNonNull(tokenType, "Null tokenType not allowed");
+        Objects.requireNonNull(grantType, "Null grantType not allowed");
+        Objects.requireNonNull(grantType, "Null rawTokenId not allowed");
+        this.sessionType = sessionType;
+        this.tokenType = tokenType;
+        this.grantType = grantType;
+        this.rawTokenId = rawTokenId;
+    }
+
+    public SessionType getSessionType() {
+        return sessionType;
+    }
+
+    public TokenType getTokenType() {
+        return tokenType;
+    }
+
+    public String getGrantType() {
+        return grantType;
+    }
+
~~~~

### Email and calendar failures are swallowed and success is reported anyway

[cal.com-ca14740](https://github.com/calcom/cal.com/pull/14740) · `packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts:165` · reviewer: CONCERN

Two problems. First, lines 169-171 catch the email error, call `console.log` with a fixed string, and drop `err`. `editLocation.handler.ts` uses the project logger (`@calcom/lib/logger`, lines 5 and 114), so this is inconsistent and loses the stack. Second, `updateCalendarAttendees` returns `void` (packages/core/EventManager.ts:596-602). `updateAllCalendarEvents` reports failures as result objects rather than throwing (EventManager.ts:921-935), and those results are discarded. When the booking has no references, the method only logs and returns (EventManager.ts:597-599). The mutation still returns `"Guests added"` (line 173) in every case. Fix: log through the logger with the error, and surface calendar failures.

Reviewer: haiku-xhigh

**Judge (MENTION):** The email error is logged without its details and calendar result failures are ignored, but the guests are already saved, so reporting success is largely right. This is mainly a diagnostics gap.

~~~~diff
+  };
+
+  if (videoCallReference) {
+    evt.videoCallData = {
+      type: videoCallReference.type,
+      id: videoCallReference.meetingId,
+      password: videoCallReference?.meetingPassword,
+      url: videoCallReference.meetingUrl,
+    };
+  }
+
+  const credentials = await getUsersCredentials(ctx.user);
+
+  const eventManager = new EventManager({
+    ...user,
+    credentials: [...credentials],
+  });
+
+  await eventManager.updateCalendarAttendees(evt, booking);
+
+  try {
+    await sendAddGuestsEmails(evt, guests);
+  } catch (err) {
+    console.log("Error sending AddGuestsEmails");
+  }
+
+  return { message: "Guests added" };
+};
~~~~

### Salesforce failure branch is unreachable

[cal.com-ca11059](https://github.com/calcom/cal.com/pull/11059) · `packages/app-store/salesforce/lib/CalendarService.ts` · reviewer: CONCERN

`parseRefreshTokenResponse` throws when validation fails and never returns `success: false`. The `if (!accessTokenParsed.success)` branch therefore never runs. Failed refreshes surface as a thrown error from the helper, not the intended `Promise.reject`. The same pattern appears in `office365`: `tokenResponse.success && ...` is always true at that point, and the removed `console.error` for failed parses means the failure is no longer logged in the caller.

Reviewer: haiku

**Judge (MENTION):** The unreachable branch and always-true guard are dead code, and failures still surface as thrown errors.

(the finding cites no line; start of this file's diff)

~~~~diff
@@ -1,26 +1,28 @@
 import type { TokenResponse } from "jsforce";
 import jsforce from "jsforce";
 import { RRule } from "rrule";
+import { z } from "zod";
 
 import { getLocation } from "@calcom/lib/CalEventParser";
 import { WEBAPP_URL } from "@calcom/lib/constants";
 import { HttpError } from "@calcom/lib/http-error";
 import logger from "@calcom/lib/logger";
 import type {
   Calendar,
   CalendarEvent,
   IntegrationCalendar,
   NewCalendarEventType,
   Person,
 } from "@calcom/types/Calendar";
 import type { CredentialPayload } from "@calcom/types/Credential";
 
 import getAppKeysFromSlug from "../../_utils/getAppKeysFromSlug";
+import parseRefreshTokenResponse from "../../_utils/oauth/parseRefreshTokenResponse";
 
 type ExtendedTokenResponse = TokenResponse & {
   instance_url: string;
 };
 
 type ContactSearchResult = {
   attributes: {
     type: string;
@@ -29,16 +31,26 @@ type ContactSearchResult = {
   Id: string;
   Email: string;
 };
 
 const sfApiErrors = {
   INVALID_EVENTWHOIDS: "INVALID_FIELD: No such column 'EventWhoIds' on sobject of type Event",
 };
 
+const salesforceTokenSchema = z.object({
+  id: z.string(),
+  issued_at: z.string(),
+  instance_url: z.string(),
+  signature: z.string(),
+  access_token: z.string(),
+  scope: z.string(),
+  token_type: z.string(),
+});
+
 export default class SalesforceCalendarService implements Calendar {
   private integrationName = "";
   private conn: Promise<jsforce.Connection>;
   private log: typeof logger;
   private calWarnings: string[] = [];
 
   constructor(credential: CredentialPayload) {
     this.integrationName = "salesforce_other_calendar";
@@ -55,16 +67,42 @@ export default class SalesforceCalendarService implements Calendar {
     if (typeof appKeys.consumer_secret === "string") consumer_secret = appKeys.consumer_secret;
     if (!consumer_key)
       throw new HttpError({ statusCode: 400, message: "Salesforce consumer key is missing." });
~~~~

### OAuth token exchange swallows errors, and network failures are uncaught

[sentry-ge67876](https://github.com/getsentry/sentry/pull/67876) · `src/sentry/integrations/github/integration.py:423-436` · reviewer: CONCERN

- `safe_urlopen` (line 423) is outside any `try`. A connection error or timeout propagates as a 500. The comment says this mirrors `OAuth2CallbackView.exchange_token`, which wraps the same request in `try` (src/sentry/identity/oauth2.py:286-288).
- `except Exception: payload = {}` (lines 428-429) logs nothing. Any failure, including a bug, becomes "invalid installation request" with no record.
- `get_user_info` (line 434) calls `raise_for_status()` (src/sentry/identity/github/provider.py:16). A 401, 403, or 5xx from api.github.com raises and is not caught.

Fix: catch the specific request and HTTP exceptions around each network call, log through `pipeline.logger` (used at oauth2.py:326), and narrow the parse `except`.

Reviewer: haiku-xhigh

**Judge (MENTION):** The uncaught network and HTTP errors and the unlogged parse `except` are real, but they need a GitHub or network failure. The flow still fails closed (a 500 or the error page) and the user can retry.

~~~~diff
+                reverse("sentry-extension-setup", kwargs={"provider_id": "github"})
+            )
+            return self.redirect(
+                f"{ghip.get_oauth_authorize_url()}?client_id={github_client_id}&state={state}&redirect_uri={redirect_uri}"
+            )
+
+        # At this point, we are past the GitHub "authorize" step
+        if request.GET.get("state") != pipeline.signature:
+            return error(request, self.active_organization)
+
+        # similar to OAuth2CallbackView.get_token_params
+        data = {
+            "code": request.GET.get("code"),
+            "client_id": github_client_id,
+            "client_secret": github_client_secret,
+        }
+
+        # similar to OAuth2CallbackView.exchange_token
+        req = safe_urlopen(url=ghip.get_oauth_access_token_url(), data=data)
+
+        try:
+            body = safe_urlread(req).decode("utf-8")
+            payload = dict(parse_qsl(body))
+        except Exception:
+            payload = {}
+
+        if "access_token" not in payload:
+            return error(request, self.active_organization)
+
+        authenticated_user_info = get_user_info(payload["access_token"])
+        if "login" not in authenticated_user_info:
+            return error(request, self.active_organization)
+
+        pipeline.bind_state("github_authenticated_user", authenticated_user_info["login"])
+        return pipeline.next_step()
+
+
~~~~

### `Delete` builds a logger with name, kind and method, then puts a different logger into the context

[grafana-gr90045](https://github.com/grafana/grafana/pull/90045) · `pkg/apiserver/rest/dualwriter_mode3.go#DualWriterMode3.Delete` · reviewer: FAIL · known bug: Medium

`log := d.Log.WithValues("name", name, "kind", options.Kind, "method", method)` is created, but the next line is `ctx = klog.NewContext(ctx, d.Log)`. The context gets the base logger, so the `name`, `kind` and `method` values are dropped from everything logged downstream. The context should carry `log`, as the other methods do.

Reviewer: haiku

**Judge (MENTION):** True at `dualwriter_mode3.go:97`, but the only effect is that downstream logs lack the name, kind and method fields. It is a one-word cleanup.

~~~~diff
-	_, _, errLS := d.Legacy.Delete(ctx, name, deleteValidation, options)
-	if errLS != nil {
-		if !apierrors.IsNotFound(errLS) {
-			log.WithValues("deleted", deleted).Error(errLS, "could not delete from legacy store")
-		}
+	return res, err
+}
+
+func (d *DualWriterMode3) Delete(ctx context.Context, name string, deleteValidation rest.ValidateObjectFunc, options *metav1.DeleteOptions) (runtime.Object, bool, error) {
+	var method = "delete"
+	log := d.Log.WithValues("name", name, "kind", options.Kind, "method", method)
+	ctx = klog.NewContext(ctx, d.Log)
+
+	startStorage := time.Now()
+	res, async, err := d.Storage.Delete(ctx, name, deleteValidation, options)
+	if err != nil {
+		log.Error(err, "unable to delete object in storage")
+		d.recordStorageDuration(true, mode3Str, options.Kind, method, startStorage)
+		return res, async, err
 	}
+	d.recordStorageDuration(false, mode3Str, name, method, startStorage)
 
-	return deleted, async, err
+	go func() {
+		startLegacy := time.Now()
+		ctx, cancel := context.WithTimeoutCause(ctx, time.Second*10, errors.New("legacy delete timeout"))
+		defer cancel()
+		_, _, err := d.Legacy.Delete(ctx, name, deleteValidation, options)
+		d.recordLegacyDuration(err != nil, mode3Str, options.Kind, method, startLegacy)
+	}()
+
+	return res, async, err
 }
 
 // Update overrides the behavior of the generic DualWriter and writes first to Storage and then to LegacyStorage.
 func (d *DualWriterMode3) Update(ctx context.Context, name string, objInfo rest.UpdatedObjectInfo, createValidation rest.ValidateObjectFunc, updateValidation rest.ValidateObjectUpdateFunc, forceAllowCreate bool, options *metav1.UpdateOptions) (runtime.Object, bool, error) {
-	log := d.Log.WithValues("name", name)
+	var method = "update"
+	log := d.Log.WithValues("name", name, "kind", options.Kind, "method", method)
 	ctx = klog.NewContext(ctx, log)
-	old, err := d.Storage.Get(ctx, name, &metav1.GetOptions{})
-	if err != nil {
-		log.WithValues("object", old).Error(err, "could not get object to update")
-		return nil, false, err
-	}
 
-	updated, err := objInfo.UpdatedObject(ctx, old)
+	startStorage := time.Now()
+	res, async, err := d.Storage.Update(ctx, name, objInfo, createValidation, updateValidation, forceAllowCreate, options)
 	if err != nil {
-		log.WithValues("object", updated).Error(err, "could not update or create object")
-		return nil, false, err
-	}
-	objInfo = &updateWrapper{
-		upstream: objInfo,
-		updated:  updated,
+		log.Error(err, "unable to update in storage")
+		d.recordLegacyDuration(true, mode3Str, options.Kind, method, startStorage)
+		return res, async, err
 	}
+	d.recordStorageDuration(false, mode3Str, options.Kind, method, startStorage)
 
-	obj, created, err := d.Storage.Update(ctx, name, objInfo, createValidation, updateValidation, forceAllowCreate, options)
-	if err != nil {
-		log.WithValues("object", obj).Error(err, "could not write to US")
-		return obj, created, err
-	}
+	go func() {
+		ctx, cancel := context.WithTimeoutCause(ctx, time.Second*10, errors.New("legacy update timeout"))
 
-	_, _, errLeg := d.Legacy.Update(ctx, name, &updateWrapper{
-		upstream: objInfo,
-		updated:  obj,
-	}, createValidation, updateValidation, forceAllowCreate, options)
-	if errLeg != nil {
-		log.Error(errLeg, "could not update object in legacy store")
-	}
-	return obj, created, err
+		startLegacy := time.Now()
+		defer cancel()
+		_, _, errObjectSt := d.Legacy.Update(ctx, name, objInfo, createValidation, updateValidation, forceAllowCreate, options)
+		d.recordLegacyDuration(errObjectSt != nil, mode3Str, options.Kind, method, startLegacy)
+	}()
+
+	return res, async, err
 }
~~~~

### Blanket `rescue nil` swallows every error from the URI parse

[discourse-graphite-ai6](https://github.com/ai-code-review-evaluation/discourse-graphite/pull/6) · `app/serializers/user_serializer.rb:138` · reviewer: CONCERN

`website_host = URI(website.to_s).host rescue nil` catches every `StandardError`, not only the parse failure it is meant for. Any other bug in that expression would silently become "no website name." Rescue `URI::InvalidURIError` explicitly. When parsing fails, the method returns nil while `website` is still present, so the attribute serializes as null. That may be the intent, but it should be an explicit branch rather than a side effect of the modifier.

Reviewer: haiku-xhigh

**Judge (MENTION):** The broad `rescue nil` is real, but it wraps only `URI(website.to_s).host`, where returning no name for an unparseable website is evidently intended. Narrowing it is a style improvement.

~~~~diff
   def bio_cooked
     object.user_profile.bio_processed
   end
 
   def website
     object.user_profile.website
   end
 
+  def website_name
+    website_host = URI(website.to_s).host rescue nil
+    discourse_host = Discourse.current_hostname
+    return if website_host.nil?
+    if website_host == discourse_host
+      # example.com == example.com
+      website_host + URI(website.to_s).path
+    elsif (website_host.split('.').length == discourse_host.split('.').length) && discourse_host.split('.').length > 2
+      # www.example.com == forum.example.com
+      website_host.split('.')[1..-1].join('.') == discourse_host.split('.')[1..-1].join('.') ? website_host + URI(website.to_s).path : website_host
+    else
+      # example.com == forum.example.com
+      discourse_host.ends_with?("." << website_host) ? website_host + URI(website.to_s).path : website_host
+    end
+  end
+
+  def include_website_name
+    website.present?
+  end
+
~~~~

### Raw column names replace the typed where inputs, so schema drift no longer fails compilation

[cal.com-ca22345](https://github.com/calcom/cal.com/pull/22345) · `packages/lib/server/service/insightsBooking.ts:164` · reviewer: CONCERN

The old conditions were typed as `Prisma.BookingTimeStatusDenormalizedWhereInput`, so a misspelled or renamed field failed `tsc`. Now the column names are string literals inside SQL: `"isTeamBooking"` (164, 168, 197, 201), `"eventParentId"` and `"eventTypeId"` (106), and `"userId"` and `"teamId"` (111, 135, 197). The view is defined in `packages/prisma/schema.prisma:1682-1708` and by the hand-written migration `packages/prisma/migrations/20250505135207_create_booking_time_status_denormalized/migration.sql`. A rename in either place compiles cleanly and fails only at query time. I checked that the names match the view today.

Reviewer: haiku-xhigh

**Judge (MENTION):** True that raw column names lose compile-time checking, but this comes with the intended move to raw SQL and the names currently match the view.

~~~~diff
     options: Extract<InsightsBookingServiceOptions, { scope: "org" }>
-  ): Promise<Prisma.BookingTimeStatusDenormalizedWhereInput> {
+  ): Promise<Prisma.Sql> {
     // Get all teams from the organization
     const teamRepo = new TeamRepository(this.prisma);
     const teamsFromOrg = await teamRepo.findAllByParentId({
       parentId: options.orgId,
       select: { id: true },
     });
     const teamIds = [options.orgId, ...teamsFromOrg.map((t) => t.id)];
 
     // Get all users from the organization
     const userIdsFromOrg =
       teamsFromOrg.length > 0
         ? (await MembershipRepository.findAllByTeamIds({ teamIds, select: { userId: true } })).map(
             (m) => m.userId
           )
         : [];
 
-    return {
-      OR: [
-        {
-          teamId: {
-            in: teamIds,
-          },
-          isTeamBooking: true,
-        },
-        ...(userIdsFromOrg.length > 0
-          ? [
-              {
-                userId: {
-                  in: Array.from(new Set(userIdsFromOrg)),
-                },
-                isTeamBooking: false,
-              },
-            ]
-          : []),
-      ],
-    };
+    const conditions: Prisma.Sql[] = [Prisma.sql`("teamId" = ANY(${teamIds})) AND ("isTeamBooking" = true)`];
+
+    if (userIdsFromOrg.length > 0) {
+      const uniqueUserIds = Array.from(new Set(userIdsFromOrg));
+      conditions.push(Prisma.sql`("userId" = ANY(${uniqueUserIds})) AND ("isTeamBooking" = false)`);
+    }
+
+    return conditions.reduce((acc, condition, index) => {
+      if (index === 0) return condition;
+      return Prisma.sql`(${acc}) OR (${condition})`;
+    });
   }
 
   private async buildTeamAuthorizationCondition(
     options: Extract<InsightsBookingServiceOptions, { scope: "team" }>
-  ): Promise<Prisma.BookingTimeStatusDenormalizedWhereInput> {
+  ): Promise<Prisma.Sql> {
     const teamRepo = new TeamRepository(this.prisma);
     const childTeamOfOrg = await teamRepo.findByIdAndParentId({
       id: options.teamId,
~~~~

### Public options type is loosened, so team scope without `teamId` compiles and silently returns nothing

[cal.com-ca22345](https://github.com/calcom/cal.com/pull/22345) · `packages/lib/server/service/insightsBooking.ts:29-34` · reviewer: CONCERN

`InsightsBookingServicePublicOptions` has `scope: "user" | "org" | "team"` with `teamId?: number`. The compiler therefore accepts `{ scope: "team", userId, orgId }`. The previous parameter type was a discriminated union that required `teamId` for team scope. The constructor's `safeParse` (lines 62-63) then sets `this.options = null` on failure, and every query silently becomes `1=0` with no error or log. That fails closed, so it is not a leak, but it hides misconfiguration. The new type also duplicates the zod schema shape at lines 10-27. Derive it with `z.input<typeof insightsBookingServiceOptionsSchema>` instead.

Reviewer: haiku-xhigh

**Judge (MENTION):** The type is looser and team scope without `teamId` now compiles, but zod rejects it and the service fails closed to `1=0`. There are no production callers.

~~~~diff
   z.object({
     scope: z.literal("team"),
     userId: z.number(),
     orgId: z.number(),
     teamId: z.number(),
   }),
 ]);
 
+export type InsightsBookingServicePublicOptions = {
+  scope: "user" | "org" | "team";
+  userId: number;
+  orgId: number;
+  teamId?: number;
+};
+
 export type InsightsBookingServiceOptions = z.infer<typeof insightsBookingServiceOptionsSchema>;
 
 export type InsightsBookingServiceFilterOptions = {
   eventTypeId?: number;
   memberUserId?: number;
 };
 
-const NOTHING = {
-  id: -1,
-} as const;
+const NOTHING_CONDITION = Prisma.sql`1=0`;
 
 export class InsightsBookingService {
   private prisma: typeof readonlyPrisma;
   private options: InsightsBookingServiceOptions | null;
~~~~

### Verifier skips all HTML inside ChoiceFormat blocks

[keycloak-ke37429](https://github.com/keycloak/keycloak/pull/37429) · `misc/theme-verifier/src/main/java/org/keycloak/themeverifier/VerifyMessageProperties.java:124-127` · reviewer: CONCERN

For `error-invalid-multivalued-size` and `linkExpirationFormatter.timePeriodUnit*`, `normalizeValue` replaces every `{N,choice,...}` block with `...` in both the translation and the English before the HTML check. A translation can put markup inside a branch, such as `{2,choice,0#<img src=x onerror=...>values|1#value|1<values}`, and it is never flagged. If any consumer renders these strings as HTML, that is an injection gap that the verifier exists to close.

Fix: neutralize only the `<` comparison operator that ChoiceFormat needs (for example `1<values`), and leave the branch bodies in the checked text. Add a fixture where markup inside a choice branch must be flagged.

Reviewer: haiku-xhigh

**Judge (MENTION):** Choice bodies are stripped before the HTML check for these keys. Exploiting that needs a malicious translation to get through review, and the HTML emails that use `linkExpirationFormatter` are still passed through `kcSanitize` at runtime.

~~~~diff
+                int end = 0;
+                while (end < sanitized.length() && end < value.length() && value.charAt(value.length() - end - 1) == sanitized.charAt(sanitized.length() - end - 1)) {
+                    end++;
+                }
+
+                messages.add("Illegal HTML in key " + key + " for file " + file + ": '" + value.substring(start, value.length() - end) + "' vs. '" + sanitized.substring(start, sanitized.length() - end) + "'");
+            }
+
+        });
+    }
+
+    private String normalizeValue(String key, String value) {
+        if (key.equals("templateHelp")) {
+            // Allow "CLAIM.<NAME>" here
+            value = value.replaceAll("CLAIM\\.<[A-Z]*>", "");
+        } else if (key.equals("optimizeLookupHelp")) {
+            // Allow "<Extensions>" here
+            value = value.replaceAll("<Extensions>", "");
+        } else if (key.startsWith("linkExpirationFormatter.timePeriodUnit") || key.equals("error-invalid-multivalued-size")) {
+            // The problem is the "<" that appears in the choice
+            value = value.replaceAll("\\{[0-9]+,choice,[^}]*}", "...");
+        }
+
+        // Unescape HTML entities, as we later also unescape HTML entities in the sanitized value
+        value = org.apache.commons.text.StringEscapeUtils.unescapeHtml4(value);
+
+        if (file.getAbsolutePath().contains("email")) {
+            // TODO: move the RTL information for emails
+            value = value.replaceAll(Pattern.quote(" style=\"direction: rtl;\""), "");
+        }
+        return value;
+    }
+
+    Pattern HTML_TAGS = Pattern.compile("<[a-z]+[^>]*>");
+
+    private boolean containsHtml(String englishValue) {
+        return HTML_TAGS.matcher(englishValue).find();
~~~~

### Script writes `../.env` relative to the caller's directory

[cal.com-ca22532](https://github.com/calcom/cal.com/pull/22532) · `scripts/test-gcal-webhooks.sh:5` · reviewer: CONCERN

`ENV_FILE="../.env"` resolves against the current working directory, not the script's location. Run from the repo root, the script creates or edits a `.env` one level above the repository, and writes `GOOGLE_WEBHOOK_URL` there instead of into the repo's `.env`. Resolve it from the script path, e.g. `ENV_FILE="$(cd "$(dirname "$0")/.." && pwd)/.env"`.

Reviewer: haiku-xhigh

**Judge (MENTION):** `../.env` does resolve against the caller's directory, so a run from the repo root writes outside the repo. This is an unreferenced local dev helper, and its output prints the `../.env` path it used.

~~~~diff
+#!/bin/bash
+
+# Configuration
+LOG_FILE="/tmp/tmole.log"
+ENV_FILE="../.env"
+TM_PORT=3000
+TM_KEYWORD="https://.*\.tunnelmole\.net"
+TMOLE_RUNNING=$(pgrep -f "tmole $TM_PORT")
+
+# Clean exit function
+cleanup() {
+  if [ "$OWNED_PID" = true ]; then
+    echo -e "\nStopping Tunnelmole (PID: $TMOLE_PID)..."
+    kill "$TMOLE_PID" 2>/dev/null
+    wait "$TMOLE_PID" 2>/dev/null
+  fi
+  exit 0
+}
+
+trap cleanup SIGINT SIGTERM
+
+# Function to extract URL from log
+extract_url_from_log() {
~~~~

### Filtering on `expr` now runs before variable interpolation, so variable-only queries can reach execution with an empty expression

[grafana-gr107534](https://github.com/grafana/grafana/pull/107534) · `shardQuerySplitting.ts:48-51` · reviewer: CONCERN

The old code interpolated first (`interpolateVariablesInQueries(...)`) and then applied `.filter((query) => query.expr)`. The new chain filters on the raw `query.expr` first and interpolates last. A target whose expr is a template variable that resolves to an empty string used to be dropped after interpolation. It now passes the filter, gets interpolated to an empty expr, and goes on to split and execute. The same ordering change applies to `hide` handling in that chain. I did not open the file, so I can't confirm whether `applyTemplateVariables` can return an empty expr in practice. The review is limited to the diff text, so this is a reading of the changed lines, not a verified defect.

Reviewer: haiku

**Judge (MENTION):** True: the shard path now filters on the raw `expr`, so a variable-only query that resolves to empty gets through. With another shardable query this can reach `runSplitQuery` with no requests and throw, but it takes a query consisting solely of an empty-valued variable, which is far-fetched.

~~~~diff
  *     - If the response is unsuccessful:
  *       . If the response is not a query error, and the group size bigger than 1, it will decrease the group size.
  *       . If the group size is already 1, it will retry the request up to 2 times.
  *       . If there are retry attempts, it will retry the current cycle, or else stop querying.
  * - Once all request groups have been executed, it will be done().
  */
 
 export function runShardSplitQuery(datasource: LokiDatasource, request: DataQueryRequest<LokiQuery>) {
-  const queries = datasource
-    .interpolateVariablesInQueries(request.targets, request.scopedVars)
+  const queries = request.targets
     .filter((query) => query.expr)
-    .filter((query) => !query.hide);
+    .filter((query) => !query.hide)
+    .map((query) => datasource.applyTemplateVariables(query, request.scopedVars, request.filters));
 
   return splitQueriesByStreamShard(datasource, request, queries);
 }
 
 function splitQueriesByStreamShard(
   datasource: LokiDatasource,
   request: DataQueryRequest<LokiQuery>,
   splittingTargets: LokiQuery[]
~~~~

### Occurrence context discards the computed `schedule_type` display value

[sentry-ge80528](https://github.com/getsentry/sentry/pull/80528) · `src/sentry/monitors/logic/incident_occurrence.py:168` · reviewer: CONCERN · known bug: High

`get_monitor_environment_context` copies the monitor config into `config` and replaces `schedule_type` with `get_schedule_type_display()` (lines 160-162). The returned dict then uses `monitor_environment.monitor.config` (line 168), so the modified copy is never used. The occurrence therefore carries the raw integer. The existing test locks this in: `tests/sentry/monitors/logic/test_mark_failed.py:119` asserts `"schedule_type": 2`, so the test passes on the wrong value. The bug was copied verbatim from `mark_failed.py`, so this refactor does not introduce it. Fix by returning `config` at line 168 and updating the test expectation to the display name. Nothing else in the repo calls this function.

Reviewer: haiku-xhigh

Also raised by haiku: "`get_monitor_environment_context` returns the original config, discarding the `schedule_type` display value" (src/sentry/monitors/logic/incident_occurrence.py:168)

Lines 160-162 copy the monitor config into `config` and replace `config["schedule_type"]` with the human-readable display name. The function then returns `monitor_environment.monitor.config` (line 168), the original unmodified dict, so the copied and transformed `config` is never used. The `"config"` key in the returned context therefore carries the raw `schedule_type` value instead of the display string the code intends to produce. The fix is to return `config` at line 168. This was carried over verbatim from `mark_failed.py`, so the defect moved with the code rather than being introduced by this change.

**Judge (MENTION):** True: line 168 returns `monitor.config` instead of the modified `config`, so `schedule_type` stays a raw integer in the occurrence context. The behavior was moved verbatim from `mark_failed.py`, so this refactor didn't introduce it, and `test_mark_failed.py:119` already expects the integer.

~~~~diff
+            "%(count)d %(status)s" % {"count": count, "status": HUMAN_FAILURE_STATUS_MAP[status]}
+            for status, count in status_counts.items()
+        ],
+        last_word=_("and"),
+    )
+
+    return _("%(problem_checkins)s check-ins detected") % {"problem_checkins": human_status}
+
+
+def get_monitor_environment_context(monitor_environment: MonitorEnvironment):
+    config = monitor_environment.monitor.config.copy()
+    if "schedule_type" in config:
+        config["schedule_type"] = monitor_environment.monitor.get_schedule_type_display()
+
+    return {
+        "id": str(monitor_environment.monitor.guid),
+        "slug": str(monitor_environment.monitor.slug),
+        "name": monitor_environment.monitor.name,
+        "config": monitor_environment.monitor.config,
+        "status": monitor_environment.get_status_display(),
+        "type": monitor_environment.monitor.get_type_display(),
+    }
~~~~

### Override containment has a dead branch and an off-by-one at the end boundary

[cal.com-ca8330](https://github.com/calcom/cal.com/pull/8330) · `packages/trpc/server/routers/viewer/slots.ts:114` · reviewer: CONCERN

`dayjs(...) === dayjs(...)` compares object references, so the zero-length branch can never be true. Line 123 uses `isAfter(end)`, so a slot that starts exactly at the override end (for example, a 10:00 slot against a 09:00–10:00 override) counts as inside and returns true. Override ends are exclusive (the lib uses `[)` at packages/lib/slots.ts:207), so this should be `isSameOrAfter`. The lib layer usually trims these slots first (packages/lib/slots.ts:90), which limits the impact, but the predicate is wrong as written.

Reviewer: haiku-xhigh

Also raised by haiku: "Date-override equality check compares dayjs objects with `===`, so it is always false" (packages/trpc/server/routers/viewer/slots.ts#checkIfIsAvailable)

Inside the `dateOverrides.find` callback, the line `if (dayjs(date.start).add(utcOffset, "minutes") === dayjs(date.end).add(utcOffset, "minutes"))` compares two distinct dayjs object references. `===` on objects is reference equality, so the condition is always false and the zero-length-override branch never runs. The intent is probably to compare timestamps, for example with `.isSame(...)` or `.valueOf()`.

**Judge (MENTION):** Both claims are true (`===` on dayjs objects is never true, and `isAfter(end)` accepts a slot starting at the override end), but `buildSlots` doesn't generate such a slot in normal cases, so the effect is marginal. The F3 rewrite of this predicate should use half-open containment, which resolves both.

~~~~diff
     return true;
   }
 
   const slotEndTime = time.add(eventLength, "minutes").utc();
   const slotStartTime = time.utc();
 
+  //check if date override for slot exists
+  let dateOverrideExist = false;
+
+  if (
+    dateOverrides.find((date) => {
+      const utcOffset = organizerTimeZone ? dayjs.tz(date.start, organizerTimeZone).utcOffset() * -1 : 0;
+
+      if (
+        dayjs(date.start).add(utcOffset, "minutes").format("YYYY MM DD") ===
+        slotStartTime.format("YYYY MM DD")
+      ) {
+        dateOverrideExist = true;
+        if (dayjs(date.start).add(utcOffset, "minutes") === dayjs(date.end).add(utcOffset, "minutes")) {
+          return true;
+        }
+        if (
+          slotEndTime.isBefore(dayjs(date.start).add(utcOffset, "minutes")) ||
+          slotEndTime.isSame(dayjs(date.start).add(utcOffset, "minutes"))
+        ) {
+          return true;
+        }
+        if (slotStartTime.isAfter(dayjs(date.end).add(utcOffset, "minutes"))) {
+          return true;
+        }
+      }
+    })
+  ) {
+    // slot is not within the date override
+    return false;
+  }
+
~~~~
