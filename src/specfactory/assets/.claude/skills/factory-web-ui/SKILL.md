---
name: factory-web-ui
description: Web interface guidance on semantic HTML, responsive CSS, accessibility, forms and loading, empty and error states, for any framework or none. Use when building or changing screens, layouts, styles or forms. Do not use for changes with no visible effect.
---

# Web Interface

The approved UX design and `.specify/memory/ux-guidelines.md` decide what to build. This skill covers
building it well.

## Structure and semantics

- Use the native element first: `button` for actions, `a href` for navigation, `label` for inputs,
  `dialog`, `table`, and headings in order. Add ARIA only where no native element fits.
- Reuse the project's design tokens, spacing and components. Do not introduce a second style system.

## Layout

- Build from the narrowest supported width up. Let grid and flex items wrap, and give flexible
  children `min-width: 0` so long content cannot stretch the page.
- Test with real extremes: long names, large numbers, no items, many items, and 200% zoom.
- Avoid fixed heights around text. Reserve space for images and late content so the page does not
  jump.
- Check that sticky headers, menus and dialogs do not hide content or focus, and that the page has no
  accidental horizontal scroll.

## Keyboard and assistive technology

- Everything clickable works by keyboard, in a logical order, with a visible focus indicator.
- On opening a dialog, move focus into it, keep it there, close on Escape, and return focus to the
  control that opened it. After deleting an item, move focus somewhere sensible.
- Give icon-only controls an accessible name. Do not rely on color alone.
- Announce results that appear without a page change, such as saves and errors, through a live region.
- Meet WCAG AA contrast, provide touch targets large enough to hit, and respect
  `prefers-reduced-motion`.

## Forms

- Give each field a visible label and the right `type`, `inputmode` and `autocomplete`.
- Validate when the user leaves a field or submits, not on the first keystroke. Put the message beside
  the field, connect it with `aria-describedby`, and focus the first invalid field on submit.
- Say what is wrong and how to fix it. Keep all entered data after any failure.
- Show server validation errors in the same place as client ones. Client checks are a convenience;
  the server decides.
- Prevent duplicate submission while showing progress, and warn before discarding unsaved work.

## States

For each view, decide what appears while loading, when empty, on failure and when only part loads.

- An empty state says why it is empty and what to do next. "No results" differs from "nothing yet".
- An error state offers a way forward, such as retry, and does not show raw technical text.
- Destructive actions ask for confirmation that names the item, or offer undo.
- Confirm success where the user is looking.

## Untrusted content

Insert user or external text as text, not HTML. If HTML is required, use the project's sanitizer.
Check that a user-supplied link uses an expected protocol.

## Framework-free pages

Keep one source of truth for state and render from it. Attach listeners once, preferably by
delegation, and remove listeners, timers and object URLs when a view goes away. Keep Back, Forward and
reload working when the script changes the view.
