---
name: factory-react
description: React component guidance on state placement, effects, data fetching, forms and performance, with a short Next.js section. Use when writing or changing React components or hooks. Do not use for frontend code without React.
---

# React

Follow the project's React version, router, data library and component library. Do not add a state,
form or data library when the project already has a way to do the job.

## State

- Keep state in the lowest component that needs it, and lift it only when siblings share it.
- Calculate values during render instead of storing them. Copying props into state makes them stale.
- Keep server data in the project's data library, not duplicated in global state.
- Put state that a user would expect to share, bookmark or reach with Back in the URL.
- Model exclusive states as one value (`status`), not several booleans that can contradict.
- To reset a component for a different record, change its `key` rather than syncing in an effect.

## Effects

- Use effects only to synchronize with something outside React. Respond to user actions in event
  handlers.
- Include every dependency. If that causes a loop, fix the design rather than silencing the lint rule.
- Clean up subscriptions, timers and listeners. Ignore or abort a request whose inputs have changed,
  so a slow earlier response cannot overwrite a newer one.
- Development Strict Mode runs effects twice; code that breaks under it has a real cleanup bug.

## Data and mutations

- Handle loading, error, empty and success for each request. Keep existing data visible while
  refreshing.
- After a mutation, update or invalidate every query that shows the changed data, including lists,
  counts and detail views.
- Prevent double submission. Use optimistic updates only with a rollback on failure.

## Components and forms

- Use stable record identifiers as list keys, not the index, when items can move or be removed.
- Do not define components inside other components; they remount and lose state on each render.
- Keep an input controlled or uncontrolled for its whole life. Preserve what the user typed when
  submission fails.
- Use an error boundary around parts that may fail independently. It does not catch errors in event
  handlers or asynchronous code.

## Performance

Measure first. Fix state placement and unnecessary work before adding `memo`, `useMemo` or
`useCallback`. Split code by route or for large rarely used parts, and virtualize lists only when they
are long enough to be slow.

## Next.js projects only

- Check whether the project uses the App Router or the Pages Router, and the installed version's
  caching rules, before writing data code. Defaults differ between versions.
- With the App Router, keep components on the server by default and place `"use client"` at the smallest interactive part.
- Never pass secrets or whole database records to client components. Values crossing the boundary
  must be serializable.
- Treat server actions and route handlers as public endpoints: authenticate, authorize and validate
  in each one.
- Revalidate the affected paths or tags after a mutation.
- Avoid rendering time, random values or browser-only state on the server; they cause hydration
  mismatches.

## Tests

Test what the user can observe, finding elements by role and label. Cover the failure state and the
changed interaction. Avoid asserting internal state or broad snapshots.
