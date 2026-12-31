# 4. Daily operation

The profiles are useful only if they are correct every morning. This page is a proposal for running the system every day. It does not describe the system at the previous company, and [`run.py`](../run.py) does not contain it. The limits of the interface come from Insider's public documentation, read on 29 December 2026. Times and thresholds are starting values.

## The main idea: if in doubt, send nothing

If something is wrong, there are two choices. The system can send profiles that may be wrong, or it can keep the profiles of yesterday. Old profiles are less useful for one day, but wrong profiles send messages to the wrong people. The proposal therefore checks the data three times and stops at the first problem:

![Daily operation: check the sources, build, test, compare, check the number of changes, send and count; if a check fails nothing is sent and the messaging tool keeps yesterday's profiles](../assets/daily-operation.svg)

| Check | Stops when | Example of what it prevents |
|---|---|---|
| Sources | A source is late, or its number of rows is more than 50% different from the same day of last week | The orders are missing, and thousands of active customers look like Minh |
| Tests | One test of the [profile](03-building-the-profile.md#mistakes-that-the-tests-prevent) fails | Orders are counted twice |
| Number of changes | More than twice the usual number of changes, or one stage grows by more than 30% in a day | A wrong rule starts a journey for the wrong people |

All steps use the date of the profile and never the current time. An older day can therefore be built again with the same result. The rest of this page contains the technical details for an engineer.

## 1. Reading the sources

| Source | Method | Why |
|---|---|---|
| Devices, users, subscriptions | Incremental read on `updated_at`, with a 3-day overlap | Rows change after they are created. The overlap catches late commits; duplicates are removed in `core` |
| Order log | Change data capture, or an incremental read on the log ID | Each status change is a row, so none may be skipped |
| App events | SDK to an event stream, partitioned by event date | Highest volume. Phones send late, so the last 3 days are read again |
| Tickets | Each help desk's API, from a saved cursor | Two systems hold the same ticket; `core` keeps one |

An incremental read on `updated_at` never sees a row that was physically deleted. Account deletions therefore need their own feed; see section 5.

## 2. Compare with what Insider has, not with yesterday

The rebuild compares today's profile with yesterday's. That assumes yesterday's send worked. If it failed for one person and their attributes do not change today, the row is identical, is not sent, and Insider stays wrong.

A table called `sync_state` removes the assumption. It keeps one row per `uuid`: a hash of the last payload Insider accepted, and when. A profile goes to the outbox, which is the list of profiles to send, when its hash differs. A failed row keeps its old hash, so the next run picks it up without a separate repair job.

## 3. From a row to a request

Endpoint: `POST /api/user/v1/upsert` ([documentation](https://academy.insiderone.com/docs/upsert-user-data-api.md)).

```json
{
  "skip_hook": false,
  "delete_null": true,
  "users": [
    {
      "identifiers": { "uuid": "u-1024" },
      "attributes": {
        "custom": {
          "order_count_30d": 3,
          "lifecycle_stage": "declining",
          "subscription_end_date": "<null>"
        }
      }
    }
  ]
}
```

| Decision | Rule | Reason |
|---|---|---|
| Values | Send the value, never a difference such as "+1" | Sending the same row twice leaves the same profile, so a retry is safe |
| Emptied attributes | Send the string `"<null>"` with `delete_null: true` | The API ignores JSON `null` and empty strings. The old value would stay and keep the person in the segment |
| Array attributes | Set `not_append: true` | The default adds to the existing list |
| Journeys | `skip_hook: false` on the daily run, `true` on a first load or backfill | Imported data can start journeys. A first load would message everyone at once |
| Anonymous people | Leave to Insider's code in the app; send from sign-up onwards | Before sign-up there is no `uuid`. In the rebuild this holds back 14 of 325 rows |
| `identify` | Send as a normal upsert on `uuid` | The app identifies the person at login, and Insider merges the anonymous history then. The upsert adds the warehouse attributes |

## 4. Batches, limits and retries

| Limit | Value | Used here |
|---|---|---|
| Users per request | 1,000 | 500 |
| Request body | 5 MB | About 0.4 MB at 500 users |
| Requests per minute | 25,000, shared with attribute deletion | 5 parallel workers |

At this size the rate limit does not bind. One million profiles with a tenth changed is 100,000 users, or 200 requests. Batches of 500 rather than 1,000 mean less to resend when one fails.

| Response | Meaning | Action |
|---|---|---|
| 200, `fail.count` = 0 | All rows accepted | Update `sync_state` |
| 200, `fail.count` > 0 | Some rows rejected | Update the accepted rows. Log the rejected ones with the reason; do not retry, because the data is wrong |
| 400 | The request is malformed or too large | Stop. This is a bug in the sender |
| 403 | Wrong token or partner name | Stop and alert |
| 429 | Over the rate limit | Pause all workers for `Retry-After`; without the header, use the backoff below |
| 500, timeout | Unknown whether it was written | Retry after 1, 2, 4, 8 and 16 seconds, plus a random part. Then leave it for the next run |

The second row matters most: a 200 does not mean every profile was written.

`send_log` keeps the snapshot date, batch number, attempt, status, accepted and failed counts, and the failed keys. It does not keep the payload, which is personal data.

## 5. Deletions and new columns

- **Deleted account:** a separate feed calls Insider's user deletion endpoint and removes the person from `user_profile`, `sync_state` and any outbox. The daily comparison only looks at people who exist today, so it would never notice.
- **New column:** register it on Insider, add it to [`attributes.yaml`](../model/attributes.yaml), then load it once with `skip_hook: true`. Every hash changes that day, so the volume check has to be raised for that run.

## 6. After the send

The numbers of accepted, rejected and abandoned profiles are added up, and the total must equal the number of profiles that should have been sent. A share of more than 1% rejected profiles causes an alert. Once a week, a sample of profiles is read back from Insider and compared with `user_profile`.

## 7. Limits of this design

- **Daily.** "Booked and left an hour ago" cannot wait for it. Those triggers should come from app events through the SDK, with the profile used only as a filter.
- **Not tested with real volume.** The sizes above are calculated from the synthetic data.
- **Order of writes.** The documentation does not state how two updates to the same person are ordered, so each person appears once per run and runs never overlap.

## Sources

[Upsert User Data](https://academy.insiderone.com/docs/upsert-user-data-api.md) · [API rate limits](https://academy.insiderone.com/docs/api-rate-limits.md) · [How identifiers work](https://academy.insiderone.com/v1/docs/how-identifiers-work-in-insider-one) · [Unique device ID](https://academy.insiderone.com/docs/app-udid)
