---
name: factory-background-jobs
description: Background work guidance on queues, workers, retries, duplicate runs, scheduled tasks and monitoring, with BullMQ, Celery and database queue notes. Use when adding or changing jobs, queues, workers or schedules. Do not use for work that finishes within the request.
---

# Background Jobs

Assume every job can run twice, run late, run out of order, or stop half way. Design for that first.

## Choose the mechanism

- Use the queue the project already has. For modest volumes a table in the existing database is often
  enough and needs no new service. Adding a broker is an architecture decision: return it to Factory
  Lead unless the plan covers it.
- An array or timer in the web process loses its work on every restart and deploy.
- On serverless platforms, work left running after the response may be stopped. Use the platform's queue
  or its documented way to extend the request.

## Adding a job

- Add it only after the database transaction commits. Otherwise it can run before the row is visible, or
  survive a rollback. When losing it is not acceptable, save an outbox row in the same transaction and
  publish from that, or use a queue stored in the same database.
- Send identifiers, not whole records or secrets, and load current data when the job runs.
- When the user is waiting, return a status they can follow, including failure.

## Running a job

- Make it safe to repeat: check the state first, use a unique key or a conditional update, and pass an
  idempotency key to payment and email providers that accept one.
- Check the work is still wanted: the record may be deleted, cancelled or already done.
- Set a time limit on the job and on each outside call.
- Split long work into resumable pieces, and record progress as each one finishes.
- Any lease or visibility timeout must exceed the longest run, or be renewed. Otherwise another worker
  starts the same job.
- Limit concurrency to what the database pool and outside services allow. If order matters for a record,
  process that record's jobs one at a time.

## Failure

- Retry temporary faults such as timeouts, 429 and 5xx, with growing, slightly random delays and a
  maximum. Do not retry invalid input or a permission failure.
- After a timeout the call may have succeeded. If it cannot be repeated safely, check its result or flag
  it for a person instead of retrying.
- Let the error reach the queue. A caught and logged error is recorded as success.
- Keep jobs that finally fail where someone can see, understand and rerun them. If a user is affected,
  tell them.

## Schedules

- With several instances, make sure only one starts the schedule.
- Decide what happens when a run overlaps the previous one or was missed while the service was down.
- Key the work by its period, such as the invoice month, so a second run does nothing.
- State the time zone. Local times are skipped or repeated when clocks change.

## Deploys and monitoring

- On shutdown, stop taking jobs, finish or release the current ones, then exit.
- Jobs queued by the old version will run on the new one. Keep payloads compatible, or drain first.
- Log the job name, identifier, attempt, duration and outcome, without personal data.
- Watch the age of the oldest waiting job and the number of failed jobs, not only whether a worker is
  running. A schedule needs an alert when it does not run.

## Tool notes

- **Database queue:** claim with `FOR UPDATE SKIP LOCKED` where supported, record an owner and a lease
  time, and return expired leases to the queue. Index the claim query and delete or archive old rows.
- **BullMQ:** jobs are attempted once unless `attempts` is set. Redis must use `noeviction`. A job
  added with an existing `jobId` is ignored, even if the earlier one has finished and is still stored.
  Blocking the event loop makes a job stall and run again. Handle the worker's `error` event.
- **Celery:** by default a task is acknowledged before it runs, so a crash loses it. `acks_late` needs a
  repeatable task, and covers a killed worker process only with `task_reject_on_worker_lost`. With a
  Redis broker, a delay longer than the visibility timeout runs the task more than once. With Django use
  `transaction.on_commit`, or `delay_on_commit` where available. Run one beat process.

## Tests

Call the job directly for its logic: a first run, a second run with the same input, a temporary failure
then success, and a final failure. Then test once through a real queue and worker. Inline or "eager" mode
does not prove serialization, retries or delivery.
